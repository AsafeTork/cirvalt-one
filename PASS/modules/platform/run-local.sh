#!/bin/sh
# CIRVALT MODULE
# ID: CV-P01-PASS-9b85ab65-2a9b-41b5-8b85-f2bcd3aa40b1
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/run-local.sh
# CIRVALT MODULE: CV-PASS-SECTION-312e2e62-3211-4cbb-99fc-a0eb71dc94c2 | Responsabilidade: PASS/modules/platform/run-local.sh. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../../.." && pwd)
REPO=$(CDPATH= cd -- "$HERE/../../.." && pwd)
ENV_FILE="$REPO/PASS/legacy/platform/.env.local"
VENV="$ROOT/PASS/legacy/.venv"

if [ ! -f "$ENV_FILE" ]; then
    python3 "$HERE/configure_local.py"
fi
set -a
. "$ENV_FILE"
set +a
export CIRVALT_SITE_DIR=${CIRVALT_SITE_DIR:-/home/tork/Projetos/Cirvalt/IMPACT/site}
export CIRVALT_TRUSTED_HOSTS=${CIRVALT_TRUSTED_HOSTS:-localhost,127.0.0.1}
export CIRVALT_PUBLIC_ORIGINS=${CIRVALT_PUBLIC_ORIGINS:-http://localhost:8765,http://127.0.0.1:8765}
APP_PORT=${CIRVALT_APP_PORT:-8765}
APP_HOST=${CIRVALT_APP_HOST:-127.0.0.1}

if [ ! -x "$VENV/bin/python" ]; then
    python3 -m venv "$VENV"
fi
"$VENV/bin/pip" install -r "$HERE/requirements.txt"
if docker info >/dev/null 2>&1; then
    docker compose --env-file "$ENV_FILE" -f "$HERE/compose.yaml" up -d postgres
    until docker exec cirvalt-p01-platform-db pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB" >/dev/null 2>&1; do sleep 1; done
else
    "$VENV/bin/python" - <<'PY'
import os
import sys
import time

import psycopg

for _ in range(30):
    try:
        with psycopg.connect(os.environ["CIRVALT_DATABASE_URL"], connect_timeout=2) as conn:
            conn.execute("SELECT 1")
        print("Using the existing local PostgreSQL service.")
        break
    except Exception:
        time.sleep(1)
else:
    print("PostgreSQL is unavailable. Start the local database with authorized Docker access.", file=sys.stderr)
    sys.exit(1)
PY
fi
"$VENV/bin/python" "$HERE/migrate.py"
cd "$ROOT"
exec "$VENV/bin/uvicorn" PASS.modules.platform.app:app --host "$APP_HOST" --port "$APP_PORT" --no-access-log
