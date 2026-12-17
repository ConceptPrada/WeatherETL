import os
import psycopg
from dotenv import load_dotenv

load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASSWORD")  # Note: matches DB_PASSWORD in your .env

DDL = """
DROP TABLE IF EXISTS weather_raw_ingest;

CREATE TABLE weather_raw_ingest (
    id              BIGSERIAL PRIMARY KEY,
    city            TEXT NOT NULL,
    latitude        DOUBLE PRECISION NOT NULL,
    longitude       DOUBLE PRECISION NOT NULL,
    fetched_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    observed_at    TIMESTAMPTZ, -- extracted from payload['current']['time'] for deduplication
    payload         JSONB NOT NULL
);


"""
"""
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