#!/bin/sh
# CIRVALT MODULE
# ID: CV-P01-IMPACT-277379d7-3329-4d30-8600-0fc20ced4192
# DOMAIN: IMPACT
# PURPOSE: CORE/specifications/archive/receiver-experiment/run.sh
set -eu
CORE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$CORE_DIR"
if [ -f "$CORE_DIR/.env" ]; then
  set -a
  . "$CORE_DIR/.env"
  set +a
fi
exec "${PYTHON:-python3}" "$CORE_DIR/cirvalt_core/server.py"
