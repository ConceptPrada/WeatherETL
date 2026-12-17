import os
import psycopg

# Connection settings matching your Docker container (override with env vars if needed)
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "postgres")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "postgres")

DDL = """
CREATE TABLE IF NOT EXISTS weather_raw_ingest (
    id              BIGSERIAL PRIMARY KEY,
    city            TEXT NOT NULL,
    latitude        DOUBLE PRECISION NOT NULL,
    longitude       DOUBLE PRECISION NOT NULL,
    fetched_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    current_time    TIMESTAMPTZ, -- extracted from payload['current']['time'] for deduplication
    payload         JSONB NOT NULL
);

-- Fast lookups by city and time
CREATE INDEX IF NOT EXISTS idx_weather_raw_city_fetched
    ON weather_raw_ingest (city, fetched_at DESC);

-- Prevent inserting duplicate pulls for the exact same observation timestamp
CREATE UNIQUE INDEX IF NOT EXISTS idx_weather_raw_dedup
    ON weather_raw_ingest (city, current_time);
"""


def init_db() -> None:
    conninfo = f"host={DB_HOST} port={DB_PORT} dbname={DB_NAME} user={DB_USER} password={DB_PASS}"

    # Using a context manager automatically commits on success and rolls back on error
    with psycopg.connect(conninfo) as conn:
        with conn.cursor() as cur:
            cur.execute(DDL)
        print("Schema created and committed successfully.")


if __name__ == "__main__":
    init_db()