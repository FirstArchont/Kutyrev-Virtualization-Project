import json
import os
import ydb


def handler(event, context):
    headers = event.get("headers") or {}
    expected_key = os.environ.get("API_KEY", "")
    supplied_key = next((v for k, v in headers.items() if k.lower() == "x-api-key"), "")

    if not expected_key or supplied_key != expected_key:
        return response(401, {"error": "Unauthorized"})

    if event.get("httpMethod") != "POST":
        return response(405, {"error": "Method not allowed"})

    try:
        body = event.get("body") or "{}"
        if event.get("isBase64Encoded"):
            import base64
            body = base64.b64decode(body).decode("utf-8")
        data = json.loads(body)

        required = [
            "show_id", "movie_id", "movie_title", "city",
            "theatre_name", "hall_name", "hall_type",
            "date", "time", "rate"
        ]
        if not isinstance(data, dict) or any(
            key not in data or data[key] is None for key in required
        ):
            return response(400, {"error": "Missing required fields"})

        show_id = int(data["show_id"])
        movie_id = int(data["movie_id"])
        rate = int(data["rate"])
        if show_id <= 0 or movie_id <= 0 or rate < 0:
            return response(400, {"error": "Invalid numeric values"})

        for key in required[2:9]:
            if not isinstance(data[key], str) or not data[key].strip():
                return response(400, {"error": "Invalid field: " + key})

        endpoint = os.environ["YDB_ENDPOINT"]
        database = os.environ["YDB_DATABASE"]

        driver = ydb.Driver(
            endpoint=endpoint,
            database=database,
            credentials=ydb.iam.MetadataUrlCredentials()
        )
        try:
            driver.wait(fail_fast=True, timeout=10)
            pool = ydb.QuerySessionPool(driver)
            try:
                def save():
                    query = """
                        DECLARE $show_id AS Uint64;
                        DECLARE $movie_id AS Uint64;
                        DECLARE $movie_title AS Utf8;
                        DECLARE $city AS Utf8;
                        DECLARE $theatre_name AS Utf8;
                        DECLARE $hall_name AS Utf8;
                        DECLARE $hall_type AS Utf8;
                        DECLARE $date AS Utf8;
                        DECLARE $time AS Utf8;
                        DECLARE $rate AS Uint32;

                        UPSERT INTO showtimes (
                            show_id, movie_id, movie_title, city,
                            theatre_name, hall_name, hall_type,
                            date, time, rate
                        ) VALUES (
                            $show_id, $movie_id, $movie_title, $city,
                            $theatre_name, $hall_name, $hall_type,
                            $date, $time, $rate
                        );
                    """
                    params = {
                        "$show_id": (show_id, ydb.PrimitiveType.Uint64),
                        "$movie_id": (movie_id, ydb.PrimitiveType.Uint64),
                        "$movie_title": (data["movie_title"], ydb.PrimitiveType.Utf8),
                        "$city": (data["city"], ydb.PrimitiveType.Utf8),
                        "$theatre_name": (data["theatre_name"], ydb.PrimitiveType.Utf8),
                        "$hall_name": (data["hall_name"], ydb.PrimitiveType.Utf8),
                        "$hall_type": (data["hall_type"], ydb.PrimitiveType.Utf8),
                        "$date": (data["date"], ydb.PrimitiveType.Utf8),
                        "$time": (data["time"], ydb.PrimitiveType.Utf8),
                        "$rate": (rate, ydb.PrimitiveType.Uint32),
                    }
                    pool.execute_with_retries(query, params)

                save()
            finally:
                pool.stop()
        finally:
            driver.stop()

        return response(200, {"status": "saved", "show_id": show_id})

    except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        return response(400, {"error": str(exc)})
    except Exception as exc:
        return response(500, {
            "error": type(exc).__name__,
            "detail": str(exc)[:1000]
        })


def response(status, payload):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload, ensure_ascii=False)
    }
