#!/bin/sh
# CIRVALT MODULE
# ID: CV-P01-PASS-70727c95-61c5-4d7c-8da7-765606390aeb
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/run-local.sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
exec "$ROOT/PASS/modules/platform/run-local.sh" "$@"
