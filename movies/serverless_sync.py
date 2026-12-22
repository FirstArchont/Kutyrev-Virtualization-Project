import json
import urllib.parse
import urllib.request

FUNCTION_URL = "https://functions.yandexcloud.net/d4e1frsgovmgdh8pfh0j"
SECRET_ID = "e6qatqrvbd4eibha2bah"
SECRET_VERSION = "e6qe4at2oe8dq61d9kfb"

METADATA_URL = (
    "http://169.254.169.254/computeMetadata/v1/"
    "instance/service-accounts/default/token"
)


def get_iam_token():
    req = urllib.request.Request(
        METADATA_URL,
        headers={"Metadata-Flavor": "Google"},
    )
    with urllib.request.urlopen(req, timeout=5) as response:
        return json.loads(response.read())["access_token"]


def get_api_key(token):
    query = urllib.parse.urlencode({"versionId": SECRET_VERSION})
    url = (
        f"https://payload.lockbox.api.cloud.yandex.net/"
        f"lockbox/v1/secrets/{SECRET_ID}/payload?{query}"
    )
    req = urllib.request.Request(
        url,
        headers={"Authorization": f"Bearer {token}"},
    )

    with urllib.request.urlopen(req, timeout=10) as response:
        payload = json.loads(response.read())

    for entry in payload.get("entries", []):
        if entry.get("key") == "api-key":
            return entry["textValue"]

    raise RuntimeError("API key not found in Lockbox")


def sync_show(show):
    token = get_iam_token()
    api_key = get_api_key(token)

    data = {
        "show_id": show.pk,
        "movie_id": show.movie_id,
        "movie_title": show.movie.name,
        "city": show.city.name,
        "theatre_name": show.theatre_name,
        "hall_name": show.hall_name,
        "hall_type": show.hall_type,
        "date": show.date.isoformat(),
        "time": show.time.isoformat(),
        "rate": show.rate,
    }

    request = urllib.request.Request(
        FUNCTION_URL,
        data=json.dumps(data).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "X-API-Key": api_key,
            "Content-Type": "application/json",
        },
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.loads(response.read().decode("utf-8"))
        if response.status != 200:
            raise RuntimeError(f"Function returned HTTP {response.status}")
        return result
