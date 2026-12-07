# CIRVALT MODULE
# ID: CV-P01-CORE-fc00bab8-7a43-447b-b275-305260562033
# DOMAIN: CORE
# PURPOSE: CORE/modules/station/runtime/mqtt_bridge.py
"""Compatibility import; transport implementation is owned by NETWORK."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from NETWORK.modules.transports.mqtt.bridge import *  # noqa: F401,F403
