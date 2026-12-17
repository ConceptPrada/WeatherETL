import os
import psycopg
from psycopg import sql
from dotenv import load_dotenv

load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASSWORD")


def debug_and_drop_all_tables() -> None:
    conninfo = f"host={DB_HOST} port={DB_PORT} dbname={DB_NAME} user={DB_USER} password={DB_PASS}"

    with psycopg.connect(conninfo, autocommit=True) as conn:
        with conn.cursor() as cur:
            # 1. Confirm which DB and user you are actually hitting
            cur.execute("SELECT current_database(), current_user, current_schema();")
            print("Connected to:", cur.fetchone())

            # 2. List ALL non-system tables across ALL schemas
            cur.execute("""
                SELECT schemaname, tablename, tableowner
                FROM pg_tables
                WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
                ORDER BY schemaname, tablename;
            """)
            tables = cur.fetchall()

            if not tables:
                print("No user tables found in ANY schema of this database.")
                return

            print(f"Found {len(tables)} table(s):")
            for schema, table, owner in tables:
                print(f"  - {schema}.{table} (owner: {owner})")
                query = sql.SQL("DROP TABLE IF EXISTS {}.{} CASCADE;").format(
                    sql.Identifier(schema),
                    sql.Identifier(table),
                )
                cur.execute(query)
                print(f"    -> Dropped {schema}.{table}")


if __name__ == "__main__":
    debug_and_drop_all_tables()