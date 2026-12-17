import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


# Connection settings matching your Docker container (override with env vars if needed)
conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 5432)),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
)

DDL = """
DROP TABLE IF EXISTS weather_raw_ingest;

CREATE TABLE weather_raw_ingest (
    id              BIGSERIAL PRIMARY KEY,
    city            TEXT NOT NULL,
    latitude        DOUBLE PRECISION NOT NULL,
    longitude       DOUBLE PRECISION NOT NULL,
    fetched_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    current_time    TIMESTAMPTZ, -- extracted from payload['current']['time'] for deduplication
    payload         JSONB NOT NULL
);

-- Fast lookups by city and time
CREATE INDEX idx_weather_raw_city_fetched
    ON weather_raw_ingest (city, fetched_at DESC);

-- Prevent inserting duplicate pulls for the exact same observation timestamp
CREATE UNIQUE INDEX idx_weather_raw_dedup
    ON weather_raw_ingest (city, current_time);
"""


def init_db() -> None:
    conninfo = f"host={DB_HOST} port={DB_PORT} dbname={DB_NAME} user={DB_USER} password={DB_PASS}"

    # Automatically commits on success and rolls back on error
    with psycopg.connect(conninfo) as conn:
        with conn.cursor() as cur:
            cur.execute(DDL)
        print("Table dropped (if it existed), recreated, and committed successfully.")


if __name__ == "__main__":
    init_db()