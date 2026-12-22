import ydb
import os

endpoint = "grpcs://ydb.serverless.yandexcloud.net:2135"
database = "/ru-central1/b1gc12je65gj8f10d55p/etnf8b5v59qhvs6r06q4"

driver = ydb.Driver(
    endpoint=endpoint,
    database=database,
    credentials=ydb.AuthTokenCredentials(os.environ["YC_IAM_TOKEN"])
)
try:
    driver.wait(fail_fast=True, timeout=15)
    with ydb.SessionPool(driver) as pool:
        def create_table(session):
            session.execute_scheme("""
                CREATE TABLE IF NOT EXISTS showtimes (
                    show_id Uint64,
                    movie_id Uint64,
                    movie_title Utf8,
                    city Utf8,
                    theatre_name Utf8,
                    hall_name Utf8,
                    hall_type Utf8,
                    date Utf8,
                    time Utf8,
                    rate Uint32,
                    PRIMARY KEY (show_id)
                );
            """)
        pool.retry_operation_sync(create_table)
    print("Таблица showtimes создана или уже существует")
finally:
    driver.stop()
