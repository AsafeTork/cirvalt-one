#!/bin/sh
# CIRVALT MODULE
# ID: CV-P01-PASS-70727c95-61c5-4d7c-8da7-765606390aeb
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/run-local.sh
# CIRVALT MODULE: CV-PASS-SECTION-a6868cf3-b7f1-43e0-9f45-8069bd7ae582 | Responsabilidade: PASS/modules/platform/run-local.sh. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
exec "$ROOT/PASS/modules/platform/run-local.sh" "$@"
