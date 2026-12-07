#!/bin/sh
# CIRVALT-ID: CV-P01-IMPACT-277379d7-3329-4d30-8600-0fc20ced4192 | DOMAIN: IMPACT | PURPOSE: backend/archive/receiver-experiment/run.sh
set -eu
BACKEND_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$BACKEND_DIR"
if [ -f "$BACKEND_DIR/.env" ]; then
  set -a
  . "$BACKEND_DIR/.env"
  set +a
fi
exec "${PYTHON:-python3}" "$BACKEND_DIR/cirvalt_core/server.py"
