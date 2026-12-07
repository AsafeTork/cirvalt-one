# CIRVALT MODULE
# ID: CV-P01-PASS-c3c2c5f7-149f-4f96-a6ac-8c4a870e21b9
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/k6/seed.py
# CIRVALT MODULE: CV-PASS-SECTION-113dafd9-0177-419d-a9b3-21fe8854c65d | Responsabilidade: PASS/modules/platform/k6/seed.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Compatibility launcher; implementation is owned by PASS."""
from pathlib import Path
import runpy, sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
runpy.run_module("PASS.modules.platform.k6.seed", run_name="__main__")
