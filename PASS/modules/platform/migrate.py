# CIRVALT MODULE
# ID: CV-P01-PASS-05ba2e10-1b72-4b36-b7a9-31e001ae549d
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/migrate.py
# CIRVALT MODULE: CV-PASS-SECTION-38f712b2-2be2-44c9-8200-dc2fad674bc5 | Responsabilidade: PASS/modules/platform/migrate.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Apply versioned PostgreSQL platform migrations once."""

import os
from pathlib import Path

import psycopg


MIGRATIONS = Path(__file__).resolve().parent / "migrations"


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
