# CIRVALT MODULE
# ID: CV-P01-CORE-4a7fddff-53b8-459a-8986-f4a12c1671e3
# DOMAIN: CORE
# PURPOSE: CORE/modules/station/runtime/server.py
# CIRVALT MODULE: CV-CORE-SECTION-da727919-e2ef-4eb5-898c-0c8f833a413b | Responsabilidade: CORE/modules/station/runtime/server.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Compatibility launcher; implementation is owned by CORE/modules/station/runtime."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from CORE.modules.station.runtime.server import main
if __name__ == "__main__":
    main()
