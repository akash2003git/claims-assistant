import os
import pathlib

import psycopg
from dotenv import load_dotenv

load_dotenv()

SCHEMA_PATH = pathlib.Path(__file__).resolve().parent.parent / "sql" / "schema.sql"


def main() -> None:
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        # Check DB connection
        print(conn.execute("SELECT version()").fetchone())

        # Apply schema
        conn.execute(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.commit()
        print("Schema applied!")

        # Verify tables & indexes
        rows = conn.execute(
            """
            SELECT tablename, indexname
            FROM pg_indexes
            WHERE schemaname = 'public'
            ORDER BY tablename, indexname
            """
        ).fetchall()
        print(rows)


if __name__ == "__main__":
    main()
