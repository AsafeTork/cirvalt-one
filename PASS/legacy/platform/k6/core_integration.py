# CIRVALT MODULE
# ID: CV-P01-PASS-4d54ff0c-4f7e-439d-9c09-8e8b9e3f1cd2
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/k6/core_integration.py
"""Compatibility launcher; implementation is owned by PASS."""
from pathlib import Path
import runpy, sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
runpy.run_module("PASS.modules.platform.k6.core_integration", run_name="__main__")
