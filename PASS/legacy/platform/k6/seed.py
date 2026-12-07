# CIRVALT MODULE
# ID: CV-P01-PASS-c3c2c5f7-149f-4f96-a6ac-8c4a870e21b9
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/k6/seed.py
"""Compatibility launcher; implementation is owned by PASS."""
from pathlib import Path
import runpy, sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
runpy.run_module("PASS.modules.platform.k6.seed", run_name="__main__")
