# CIRVALT MODULE
# ID: CV-P01-CORE-e5ddc48c-c791-4650-b618-52d072e86999
# DOMAIN: CORE
# PURPOSE: CORE/modules/station/runtime/corectl.py
"""Compatibility launcher; implementation is owned by CORE/modules/station/runtime."""
from pathlib import Path
import runpy
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
runpy.run_module("CORE.modules.station.runtime.corectl", run_name="__main__")
