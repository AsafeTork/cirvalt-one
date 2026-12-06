"""Apply versioned PostgreSQL platform migrations once."""

import os
from pathlib import Path

import psycopg


ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = ROOT / "migrations"


def main():
    dsn = os.environ["CIRVALT_DATABASE_URL"]
    with psycopg.connect(dsn) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS cirvalt_schema_migrations "
            "(name text PRIMARY KEY, applied_at timestamptz NOT NULL DEFAULT now())"
        )
        for path in sorted(MIGRATIONS.glob("*.sql")):
            applied = conn.execute(
                "SELECT 1 FROM cirvalt_schema_migrations WHERE name=%s", (path.name,)
            ).fetchone()
            if applied:
                continue
            sql = path.read_text(encoding="utf-8")
            with conn.transaction():
                conn.execute(sql, prepare=False)
                conn.execute("INSERT INTO cirvalt_schema_migrations(name) VALUES(%s)",
                             (path.name,))
            print("applied", path.name)


if __name__ == "__main__":
    main()
