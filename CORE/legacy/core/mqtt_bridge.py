# CIRVALT MODULE
# ID: CV-P01-CORE-fc00bab8-7a43-447b-b275-305260562033
# DOMAIN: CORE
# PURPOSE: CORE/modules/station/runtime/mqtt_bridge.py
# CIRVALT MODULE: CV-CORE-SECTION-15cf9f76-ef26-41c5-b766-07d483ebbc13 | Responsabilidade: CORE/modules/station/runtime/mqtt_bridge.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Compatibility import; transport implementation is owned by NETWORK."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from NETWORK.modules.transports.mqtt.bridge import *  # noqa: F401,F403
