import os
import psycopg
from psycopg import sql
from dotenv import load_dotenv

load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASSWORD")  # Note: matches DB_PASSWORD in your .env


def drop_all_tables(schema: str = "public") -> None:
    conninfo = f"host={DB_HOST} port={DB_PORT} dbname={DB_NAME} user={DB_USER} password={DB_PASS}"

    # Automatically commits on success and rolls back on error
    with psycopg.connect(conninfo) as conn:
        with conn.cursor() as cur:
            # Fetch all base tables in the target schema
            cur.execute(
                """
                SELECT tablename
                FROM pg_tables
                WHERE schemaname = %s;
                """,
                (schema,),
            )
            tables = [row[0] for row in cur.fetchall()]

            if not tables:
                print(f"No tables found in schema '{schema}'.")
                return

            for table in tables:
                # Safely quote schema and table identifiers to avoid SQL injection/casing issues
                query = sql.SQL("DROP TABLE IF EXISTS {}.{} CASCADE;").format(
                    sql.Identifier(schema),
                    sql.Identifier(table),
                )
                cur.execute(query)
                print(f"Dropped table: {schema}.{table}")

        print(f"Successfully dropped {len(tables)} table(s) with CASCADE and committed.")


if __name__ == "__main__":
    drop_all_tables()