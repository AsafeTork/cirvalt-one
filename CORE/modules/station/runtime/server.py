#!/usr/bin/env python3
# CIRVALT MODULE
# ID: CV-P01-CORE-4a4403cc-c72b-496c-8ca3-6b0fcb9e90af
# DOMAIN: CORE
# PURPOSE: CORE/modules/station/runtime/server.py
# CIRVALT MODULE: CV-CORE-SECTION-08a2976f-2d2d-48b2-b2d9-56cf5bcb1542 | Responsabilidade: CORE/modules/station/runtime/server.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Small offline-first HTTP service for the CIRVALT ONE P01 station.

This service records local data and exposes status. It deliberately does not
command motors or convert model predictions into physical decisions.
Compatible with Python 3.8 and the standard library only.
"""

import datetime
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import ssl
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import parse_qs, urlsplit

PROJECT_ROOT = next((parent for parent in Path(__file__).resolve().parents if (parent / "CORE").is_dir() and (parent / "NETWORK").is_dir()), Path(__file__).resolve().parent)
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
try:
    from NETWORK.modules.transports.mqtt.bridge import MQTTBridge, test_connection as test_mqtt_connection
except ImportError:  # installed notebook image keeps this adapter beside server.py
    from mqtt_bridge import MQTTBridge, test_connection as test_mqtt_connection


# CIRVALT-MODULE: CV-P01-CORE-BOOTSTRAP-6e5e6cfd-ea13-48c3-8ac5-e4e8e62bc51f | core bootstrap
def load_local_config():
    config_path = Path("/etc/cirvalt-core.conf")
    if not config_path.is_file():
        return
    for line in config_path.read_text(encoding="utf-8").splitlines():
        key, separator, value = line.partition("=")
        if separator and key.startswith("CIRVALT_CORE_") and key not in os.environ:
            os.environ[key] = value


load_local_config()
ROOT = Path(__file__).resolve().parent
WEB_DIR = ROOT / "web"
SCHEMA = ROOT / "schema.sql"
DATA_DIR = Path(os.environ.get("CIRVALT_CORE_DATA_DIR", "/var/lib/cirvalt-core"))
DB_PATH = DATA_DIR / "core.sqlite3"
STATION_ID = os.environ.get("CIRVALT_CORE_STATION_ID", "one-p01")
BIND = os.environ.get("CIRVALT_CORE_BIND", "0.0.0.0")
PORT = int(os.environ.get("CIRVALT_CORE_PORT", "8088"))
DEVICE_TOKEN = os.environ.get("CIRVALT_CORE_DEVICE_TOKEN", "")
ADMIN_TOKEN = os.environ.get("CIRVALT_CORE_ADMIN_TOKEN", "")
PLATFORM_URL = os.environ.get("CIRVALT_CORE_PLATFORM_URL", "").rstrip("/")
PLATFORM_TOKEN = os.environ.get("CIRVALT_CORE_PLATFORM_TOKEN", "")
ALLOWED_ORIGINS = [o.strip() for o in os.environ.get("CIRVALT_CORE_ALLOWED_ORIGINS", "").split(",") if o.strip()]
PLATFORM_CLAIM_KEY = base64.urlsafe_b64decode(
    os.environ.get("CIRVALT_CORE_PLATFORM_CLAIM_KEY", ""))
MAX_BODY = 64 * 1024
EVENT_TYPES = {
    "item_detected", "item_removed", "route_started", "route_completed",
    "deposit_confirmed", "fault", "session_closed",
}
ACTIVE_SESSION_STATES = (
    "reserved", "item_present", "evaluating", "accepted", "rejected",
    "awaiting_removal", "collecting", "fault",
)
MODEL_STATUSES = {"available", "unknown", "unavailable", "error"}
DECISIONS = {"accept", "reject", "review", "pending"}
SOURCES = {"esp32", "camera_app", "platform"}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,99}$")


def now_utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")


# CIRVALT-MODULE: CV-P01-CORE-LOCAL-STORE-b287b3c0-475f-4174-81dd-b4ea5bc469a5 | core local store
def connect_db():
    DATA_DIR.mkdir(mode=0o750, parents=True, exist_ok=True)
    db = sqlite3.connect(str(DB_PATH), timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("PRAGMA busy_timeout = 10000")
    return db


def active_station_session(db):
    states = ",".join("?" for _ in ACTIVE_SESSION_STATES)
    return db.execute(
        "SELECT session_id,state FROM local_sessions WHERE station_id=? "
        "AND state IN ({}) ORDER BY updated_at DESC LIMIT 1".format(states),
        (STATION_ID, *ACTIVE_SESSION_STATES),
    ).fetchone()


def initialize():
    DATA_DIR.mkdir(mode=0o750, parents=True, exist_ok=True)
    with connect_db() as db:
        db.execute("PRAGMA journal_mode = WAL")
        db.executescript(SCHEMA.read_text(encoding="utf-8"))
    try:
        os.chmod(DB_PATH, 0o640)
    except OSError:
        pass


def load_mqtt_config():
    with connect_db() as db:
        row = db.execute(
            "SELECT host,port,tls,username,password,updated_at FROM mqtt_config WHERE singleton=1"
        ).fetchone()
    return dict(row) if row else None


def write_station_channel(channel, value):
    with connect_db() as db:
        row = db.execute("SELECT state_json FROM station_state WHERE station_id=?",
                         (STATION_ID,)).fetchone()
        state = json.loads(row["state_json"]) if row else {}
        state[channel] = value
        if channel == "availability":
            state["esp32"] = value.get("state", "unknown")
        elif channel == "telemetry":
            state["telemetry_received_at"] = now_utc()
        db.execute(
            "INSERT INTO station_state(station_id,observed_at,state_json) VALUES(?,?,?) "
            "ON CONFLICT(station_id) DO UPDATE SET observed_at=excluded.observed_at,"
            "state_json=excluded.state_json",
            (STATION_ID, now_utc(), json.dumps(state, separators=(",", ":"))),
        )


mqtt_bridge = None


def code_digest(code):
    normalized = re.sub(r"[-\s]", "", str(code)).upper()
    if not re.fullmatch(r"[0-9]{6}", normalized):
        return None
    return hashlib.sha256(normalized.encode("ascii")).hexdigest()


def new_code():
    return "{:06d}".format(secrets.randbelow(1000000))


# CIRVALT-MODULE: CV-P01-CORE-PLATFORM-TRANSPORT-536cbeda-7987-4a85-a874-3fbd6556db52 | core platform transport
def platform_request(path, method="GET", payload=None, timeout=3):
    if not PLATFORM_URL or not PLATFORM_TOKEN:
        return None
    headers = {"X-Core-Token": PLATFORM_TOKEN, "Accept": "application/json"}
    data = None
    if payload is not None:
        data = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = Request(PLATFORM_URL + path, data=data, headers=headers, method=method)
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read(64 * 1024).decode("utf-8")
            return response.status, json.loads(raw) if raw else {}
    except (HTTPError, URLError, TimeoutError, OSError, ValueError):
        return None


def local_request(path, payload, timeout=3):
    request = Request(
        "http://127.0.0.1:{}{}".format(PORT, path),
        data=json.dumps(payload, separators=(",", ":")).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read(64 * 1024).decode("utf-8")
            return response.status, json.loads(raw) if raw else {}
    except HTTPError as exc:
        try:
            return exc.code, json.loads(exc.read(8192).decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return exc.code, {}
    except (URLError, TimeoutError, OSError, ValueError):
        return None


def execute_platform_command(cmd):
    """Executa um comando enfileirado pela plataforma publicando no MQTT do ESP32."""
    kind = cmd.get("kind")
    payload = cmd.get("payload") or {}
    if not mqtt_bridge or not mqtt_bridge.current_state().get("connected"):
        return "failed", {"error": "esp32_or_mqtt_offline"}
    try:
        if kind == "led":
            color, state = payload.get("color"), payload.get("state")
            if color not in ("red", "green") or state not in ("on", "off"):
                return "failed", {"error": "led_command_invalid"}
            mqtt_bridge.publish("cirvalt/v1/{}/led/{}/set".format(STATION_ID, color), state.upper())
            return "complete", {"sent": True}
        if kind == "servo":
            servo, angle = payload.get("servo"), payload.get("angle_deg")
            if servo not in ("door", "tray") or not isinstance(angle, (int, float)) or isinstance(angle, bool):
                return "failed", {"error": "servo_command_invalid"}
            mqtt_bridge.publish("cirvalt/v1/{}/servo/{}/set".format(STATION_ID, servo), json.dumps({"angle_deg": angle}))
            return "complete", {"sent": True, "servo": servo, "angle_deg": angle}
        if kind == "scale_tare":
            mqtt_bridge.publish("cirvalt/v1/{}/scale/tare/set".format(STATION_ID), "TARE")
            return "complete", {"sent": True}
    except Exception as exc:
        return "failed", {"error": str(exc)[:120]}
    return "failed", {"error": "command_kind_unsupported"}


scale_config_cache = [None]  # ultima calibracao relayada (evita republicar a cada ciclo)


def platform_sync_snapshot():
    if not PLATFORM_URL or not PLATFORM_TOKEN:
        return
    try:
        with connect_db() as db:
            row = db.execute("SELECT state_json FROM station_state WHERE station_id=?",
                             (STATION_ID,)).fetchone()
            state = json.loads(row["state_json"]) if row else {}
            active = active_station_session(db)
            state["process"] = {"active": bool(active), "state": active["state"] if active else "idle"}
        platform_request("/v1/station/heartbeat", "POST", {"state": state})
        config = platform_request("/v1/station/config")
        if config and config[1].get("configured"):
            value = config[1]
            current = load_mqtt_config()
            proposed = {"host": value["host"], "port": int(value["port"]),
                        "tls": int(bool(value.get("tls"))), "username": value.get("username", ""),
                        "password": value.get("password", "")}
            if not current or any(current.get(key) != item for key, item in proposed.items()):
                with connect_db() as db:
                    db.execute(
                        "INSERT INTO mqtt_config(singleton,host,port,tls,username,password,updated_at) "
                        "VALUES(1,?,?,?,?,?,?) ON CONFLICT(singleton) DO UPDATE SET host=excluded.host,"
                        "port=excluded.port,tls=excluded.tls,username=excluded.username,"
                        "password=excluded.password,updated_at=excluded.updated_at",
                        (proposed["host"], proposed["port"], proposed["tls"],
                         proposed["username"], proposed["password"], now_utc()),
                    )
                if mqtt_bridge:
                    mqtt_bridge.reconnect()
        claims = platform_request("/v1/station/claims")
        if claims:
            for claim in claims[1].get("claims", []):
                result = local_request("/v1/sessions/claim", claim)
                if result and result[0] in (200, 201):
                    platform_request("/v1/station/claims/ack", "POST", {
                        "request_id": claim["request_id"], "status": "complete",
                        "result": {"session": result[1].get("session", {})},
                    })
                elif result:
                    platform_request("/v1/station/claims/ack", "POST", {
                        "request_id": claim["request_id"], "status": "failed",
                        "result": {"error": result[1].get("error", "claim_failed")},
                    })
        scalecfg = platform_request("/v1/station/scale/config")
        if scalecfg and scalecfg[1].get("configured") and mqtt_bridge:
            novo = {"offset": scalecfg[1].get("offset_counts"), "factor": scalecfg[1].get("factor_counts_per_g")}
            if novo != scale_config_cache[0]:
                mqtt_bridge.publish("cirvalt/v1/{}/scale/config".format(STATION_ID), json.dumps(novo))
                scale_config_cache[0] = novo
        cmds = platform_request("/v1/station/commands")
        if cmds:
            for cmd in cmds[1].get("commands", []):
                status, result = execute_platform_command(cmd)
                platform_request("/v1/station/commands/ack", "POST", {"id": cmd["id"], "status": status, "result": result})
    except Exception:
        # Keep the local station loop alive when the platform or network is absent.
        return


def platform_sync_loop():
    while True:
        platform_sync_snapshot()
        time.sleep(3)


def valid_id(value):
    return isinstance(value, str) and bool(ID_RE.fullmatch(value))


# CIRVALT-MODULE: CV-P01-CORE-CLAIM-VALIDATION-69b9aca3-bce3-4013-8e63-993f1af4213c | core claim validation
def verify_platform_claim(body, station_id, code, request_id):
    """Bind a one-use station code to an authenticated platform account."""
    if len(PLATFORM_CLAIM_KEY) < 32:
        raise APIError(503, "platform_claim_not_configured")
    user_ref = body.get("user_ref")
    issued_at = body.get("platform_issued_at")
    signature = body.get("platform_signature")
    if not valid_id(user_ref) or not isinstance(issued_at, str) or not issued_at.isdigit():
        raise APIError(401, "platform_identity_required")
    if not isinstance(signature, str) or len(signature) != 64:
        raise APIError(401, "platform_identity_required")
    try:
        issued = int(issued_at)
    except ValueError:
        raise APIError(401, "platform_identity_required")
    if abs(int(datetime.datetime.now(datetime.timezone.utc).timestamp()) - issued) > 60:
        raise APIError(401, "platform_assertion_expired")
    digest = code_digest(code)
    if digest is None:
        raise APIError(404, "code_unavailable")
    message = "\n".join(("v1", station_id, user_ref, request_id,
                          hashlib.sha256(re.sub(r"[-\s]", "", str(code)).encode("ascii")).hexdigest(),
                          issued_at))
    expected = hmac.new(PLATFORM_CLAIM_KEY, message.encode("utf-8"),
                        hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature, expected):
        raise APIError(401, "platform_identity_required")
    return user_ref


def json_safe(value):
    try:
        encoded = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    except (TypeError, ValueError):
        raise ValueError("invalid_json_value")
    if len(encoded.encode("utf-8")) > MAX_BODY:
        raise ValueError("payload_too_large")
    return encoded


# CIRVALT-MODULE: CV-P01-CORE-HTTP-ERRORS-d1dad78c-c07a-4378-abb7-92fdd0cf1505 | core http errors
class APIError(Exception):
    def __init__(self, status, code):
        self.status = status
        self.code = code


# CIRVALT-MODULE: CV-P01-CORE-STATION-HTTP-0b5a35b9-e9fb-4599-9500-f97e519a5760 | core station http
class Handler(BaseHTTPRequestHandler):
    server_version = "CirvaltCore/0.1"
    sys_version = ""

    def log_message(self, fmt, *args):
        # Do not log request bodies, authorization headers, codes, or query data.
        message = fmt % args
        print("{} {} {}".format(self.client_address[0], self.command, message),
              flush=True)

    def send_json(self, status, value):
        body = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        encoded = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        origin = self.headers.get("Origin", "")
        if origin and origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Headers",
                         "Authorization, Content-Type, Idempotency-Key")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS")
        self.end_headers()
        self.wfile.write(encoded)

    def do_OPTIONS(self):
        self.send_response(204)
        origin = self.headers.get("Origin", "")
        if origin and origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Headers",
                         "Authorization, Content-Type, Idempotency-Key")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def read_json(self):
        raw_length = self.headers.get("Content-Length", "")
        try:
            length = int(raw_length)
        except (TypeError, ValueError):
            raise APIError(411, "content_length_required")
        if length < 0 or length > MAX_BODY:
            raise APIError(413, "payload_too_large")
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise APIError(400, "invalid_json")
        if not isinstance(body, dict):
            raise APIError(400, "json_object_required")
        return body

    def require_token(self, role):
        expected = DEVICE_TOKEN if role == "device" else ADMIN_TOKEN
        if not expected:
            raise APIError(503, "service_credentials_not_configured")
        header = self.headers.get("Authorization", "")
        scheme, separator, presented = header.partition(" ")
        if (scheme.lower() != "bearer" or not separator or
                not hmac.compare_digest(presented, expected)):
            raise APIError(401, "unauthorized")

    def do_GET(self):
        path = urlsplit(self.path).path.rstrip("/") or "/"
        try:
            if path == "/healthz":
                return self.send_json(200, {
                    "status": "ok", "service": "cirvalt-one-p01-core",
                    "station_id": STATION_ID, "mode": "offline-capable",
                })
            if path == "/":
                return self.send_file("station.html", "text/html; charset=utf-8")
            if path == "/participar":
                return self.send_file("index.html", "text/html; charset=utf-8")
            if path == "/assets/cirvalt-one.svg":
                return self.send_file("cirvalt-one.svg", "image/svg+xml")
            if path == "/v1/ranking":
                # No platform or validated score ledger is connected yet.
                # Returning an honest empty state keeps the UI contract real.
                return self.send_json(200, {
                    "entries": [], "count": 0, "available": False,
                    "reason": "ranking_source_not_connected",
                })
            if path == "/v1/station/status":
                self.require_token("device")
                with connect_db() as db:
                    row = db.execute(
                        "SELECT observed_at,state_json FROM station_state "
                        "WHERE station_id=?", (STATION_ID,)
                    ).fetchone()
                if row is None:
                    return self.send_json(200, {
                        "station_id": STATION_ID, "status": "not_reported",
                        "observed_at": None, "state": None,
                    })
                return self.send_json(200, {
                    "station_id": STATION_ID, "observed_at": row["observed_at"],
                    "state": json.loads(row["state_json"]),
                })
            if path == "/v1/admin/status":
                self.require_token("admin")
                with connect_db() as db:
                    row = db.execute(
                        "SELECT observed_at,state_json FROM station_state WHERE station_id=?",
                        (STATION_ID,),
                    ).fetchone()
                    active_session = active_station_session(db)
                state = json.loads(row["state_json"]) if row else {}
                config = load_mqtt_config()
                bridge = mqtt_bridge.current_state() if mqtt_bridge else {
                    "connected": False, "last_message_at": None, "error": "not_started"
                }
                return self.send_json(200, {
                    "station_id": STATION_ID,
                    "core": {"status": "ok", "mode": "offline-capable"},
                    "observed_at": row["observed_at"] if row else None,
                    "state": state,
                    "process": {
                        "active": active_session is not None,
                        "state": active_session["state"] if active_session else "idle",
                    },
                    "mqtt": {"configured": bool(config), "connected": bridge["connected"],
                             "last_message_at": bridge.get("last_message_at"),
                             "error": bridge.get("error")},
                })
            if path == "/v1/admin/mqtt":
                self.require_token("admin")
                config = load_mqtt_config()
                if not config:
                    return self.send_json(200, {"configured": False})
                return self.send_json(200, {
                    "configured": True, "host": config["host"],
                    "port": config["port"], "tls": bool(config["tls"]),
                    "username": config["username"],
                    "password_configured": bool(config["password"]),
                    "updated_at": config["updated_at"],
                    "topic_prefix": "cirvalt/v1/{}".format(STATION_ID),
                })
            if path == "/v1/events/pending":
                self.require_token("admin")
                query = parse_qs(urlsplit(self.path).query)
                try:
                    limit = min(max(int(query.get("limit", ["100"])[0]), 1), 500)
                except ValueError:
                    raise APIError(400, "invalid_limit")
                with connect_db() as db:
                    rows = db.execute(
                        "SELECT event_id,station_id,session_id,event_type,sequence,"
                        "occurred_at,recorded_at,payload_json FROM physical_events "
                        "WHERE sync_state IN ('queued','conflict') "
                        "ORDER BY recorded_at LIMIT ?", (limit,)
                    ).fetchall()
                events = []
                for row in rows:
                    item = dict(row)
                    item["payload"] = json.loads(item.pop("payload_json"))
                    events.append(item)
                return self.send_json(200, {"events": events, "count": len(events)})
            if path.startswith("/v1/sessions/"):
                self.require_token("device")
                session_id = path.rsplit("/", 1)[-1]
                try:
                    session_id = str(uuid.UUID(session_id))
                except (ValueError, AttributeError):
                    raise APIError(400, "invalid_session_id")
                with connect_db() as db:
                    row = db.execute(
                        "SELECT session_id,station_id,user_ref,state,policy_version,"
                        "created_at,updated_at FROM local_sessions WHERE session_id=?",
                        (session_id,)
                    ).fetchone()
                if row is None:
                    raise APIError(404, "session_not_found")
                return self.send_json(200, dict(row))
            raise APIError(404, "not_found")
        except APIError as exc:
            self.send_json(exc.status, {"error": exc.code})
        except Exception:
            self.send_json(500, {"error": "internal_error"})

    def send_file(self, filename, content_type):
        path = WEB_DIR / filename
        if not path.is_file():
            return self.send_json(404, {"error": "not_found"})
        payload = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)

    def do_PUT(self):
        path = urlsplit(self.path).path.rstrip("/")
        try:
            if path == "/v1/admin/mqtt":
                self.require_token("admin")
                body = self.read_json()
                host = body.get("host")
                port = body.get("port")
                tls = body.get("tls")
                username = body.get("username", "")
                password = body.get("password", "")
                if (not isinstance(host, str) or not host.strip() or len(host) > 253 or
                        any(ch.isspace() for ch in host) or "://" in host):
                    raise APIError(422, "mqtt_host_invalid")
                if not isinstance(port, int) or isinstance(port, bool) or not 1 <= port <= 65535:
                    raise APIError(422, "mqtt_port_invalid")
                if not isinstance(tls, bool):
                    raise APIError(422, "mqtt_tls_required")
                if not isinstance(username, str) or len(username) > 256:
                    raise APIError(422, "mqtt_username_invalid")
                if not isinstance(password, str) or len(password) > 1024:
                    raise APIError(422, "mqtt_password_invalid")
                old = load_mqtt_config()
                if password == "" and old:
                    password = old["password"]
                with connect_db() as db:
                    db.execute(
                        "INSERT INTO mqtt_config(singleton,host,port,tls,username,password,updated_at) "
                        "VALUES(1,?,?,?,?,?,?) ON CONFLICT(singleton) DO UPDATE SET "
                        "host=excluded.host,port=excluded.port,tls=excluded.tls,"
                        "username=excluded.username,password=excluded.password,updated_at=excluded.updated_at",
                        (host.strip(), port, int(tls), username, password, now_utc()),
                    )
                if mqtt_bridge:
                    mqtt_bridge.reconnect()
                return self.send_json(200, {"saved": True, "password_configured": bool(password)})

            if path != "/v1/station/status":
                raise APIError(404, "not_found")
            self.require_token("device")
            body = self.read_json()
            state = body.get("state")
            if not isinstance(state, dict):
                raise APIError(400, "state_object_required")
            encoded = json_safe(state)
            observed_at = body.get("observed_at") or now_utc()
            if not isinstance(observed_at, str) or len(observed_at) > 40:
                raise APIError(400, "invalid_observed_at")
            with connect_db() as db:
                db.execute(
                    "INSERT INTO station_state(station_id,observed_at,state_json) "
                    "VALUES(?,?,?) ON CONFLICT(station_id) DO UPDATE SET "
                    "observed_at=excluded.observed_at,state_json=excluded.state_json",
                    (STATION_ID, observed_at, encoded)
                )
            self.send_json(200, {"stored": True, "station_id": STATION_ID,
                                 "observed_at": observed_at})
        except APIError as exc:
            self.send_json(exc.status, {"error": exc.code})
        except ValueError as exc:
            self.send_json(400, {"error": str(exc)})
        except Exception:
            self.send_json(500, {"error": "internal_error"})

    def do_POST(self):
        path = urlsplit(self.path).path.rstrip("/")
        try:
            body = self.read_json()
            if path == "/v1/admin/mqtt/test":
                self.require_token("admin")
                config = load_mqtt_config()
                if not config:
                    raise APIError(409, "mqtt_not_configured")
                try:
                    test_mqtt_connection(config)
                except (OSError, ValueError, ssl.SSLError, ConnectionError) as exc:
                    self.send_json(200, {"ok": False, "error": type(exc).__name__})
                    return
                return self.send_json(200, {"ok": True, "message": "mqtt_connected"})

            if path == "/v1/admin/components/test":
                self.require_token("admin")
                component = body.get("component")
                if component in ("presence", "weight"):
                    with connect_db() as db:
                        row = db.execute(
                            "SELECT state_json FROM station_state WHERE station_id=?",
                            (STATION_ID,),
                        ).fetchone()
                    state = json.loads(row["state_json"]) if row else {}
                    telemetry = state.get("telemetry", {})
                    key = "presence" if component == "presence" else "scale_g"
                    value = telemetry.get(key)
                    if value is None:
                        return self.send_json(200, {
                            "component": component, "status": "not_reported",
                            "message": "Sensor não configurado ou sem leitura reportada.",
                        })
                    return self.send_json(200, {
                        "component": component, "status": "reading",
                        "value": value, "observed_at": state.get("telemetry_received_at"),
                        "message": "Leitura recebida; isso não é calibração física.",
                    })
                if component not in ("led_red", "led_green"):
                    raise APIError(422, "component_test_not_supported")
                with connect_db() as db:
                    active_session = active_station_session(db)
                if active_session:
                    raise APIError(409, "station_process_active")
                if not mqtt_bridge or not mqtt_bridge.current_state().get("connected"):
                    raise APIError(503, "esp32_or_mqtt_offline")
                color = "red" if component == "led_red" else "green"
                base = "cirvalt/v1/{}/led/{}/set".format(STATION_ID, color)
                mqtt_bridge.publish(base, "ON")
                deadline = time.monotonic() + 3
                observed = None
                while time.monotonic() < deadline:
                    with connect_db() as db:
                        row = db.execute(
                            "SELECT state_json FROM station_state WHERE station_id=?",
                            (STATION_ID,),
                        ).fetchone()
                    current = json.loads(row["state_json"]).get("leds", {}) if row else {}
                    if current.get(color) is True:
                        observed = True
                        break
                    time.sleep(0.1)
                mqtt_bridge.publish(base, "OFF")
                if observed is None:
                    return self.send_json(200, {
                        "component": component, "status": "no_ack",
                        "message": "Comando enviado sem confirmação de estado.",
                    })
                return self.send_json(200, {
                    "component": component, "status": "passed",
                    "message": "LED respondeu ao teste; comando de desligar enviado.",
                })

            if path == "/v1/admin/led":
                self.require_token("admin")
                color = body.get("color")
                target = body.get("state")
                if color not in ("red", "green") or target not in ("on", "off"):
                    raise APIError(422, "led_command_invalid")
                with connect_db() as db:
                    active_session = active_station_session(db)
                if active_session:
                    raise APIError(409, "station_process_active")
                if not mqtt_bridge or not mqtt_bridge.current_state().get("connected"):
                    raise APIError(503, "esp32_or_mqtt_offline")
                mqtt_bridge.publish(
                    "cirvalt/v1/{}/led/{}/set".format(STATION_ID, color),
                    target.upper(),
                )
                return self.send_json(202, {
                    "sent": True, "color": color, "state": target,
                    "confirmed": False,
                    "message": "Comando enviado; aguarde confirmação do ESP32.",
                })

            if path == "/v1/admin/servo":
                self.require_token("admin")
                if not mqtt_bridge or not mqtt_bridge.current_state().get("connected"):
                    raise APIError(503, "esp32_or_mqtt_offline")
                servo = body.get("servo")
                angle = body.get("angle_deg")
                if servo not in ("door", "tray") or not isinstance(angle, (int, float)) or isinstance(angle, bool):
                    raise APIError(422, "servo_command_invalid")
                with connect_db() as db:
                    active_session = active_station_session(db)
                    row = db.execute("SELECT state_json FROM station_state WHERE station_id=?",
                                     (STATION_ID,)).fetchone()
                if active_session:
                    raise APIError(409, "station_process_active")
                state = json.loads(row["state_json"]) if row else {}
                telemetry = state.get("telemetry", {})
                capabilities = telemetry.get("capabilities", {})
                limits = telemetry.get("servo_limits_deg", {}).get(servo)
                if (capabilities.get("servo_control") is not True or
                        telemetry.get("servo_limits_verified") is not True or
                        not isinstance(limits, list) or len(limits) != 2):
                    raise APIError(409, "servo_limits_or_firmware_unverified")
                low, high = limits
                if (not isinstance(low, (int, float)) or not isinstance(high, (int, float))
                        or low >= high):
                    raise APIError(409, "servo_limits_invalid")
                if not low <= angle <= high:
                    raise APIError(422, "servo_angle_out_of_limits")
                mqtt_bridge.publish(
                    "cirvalt/v1/{}/servo/{}/set".format(STATION_ID, servo),
                    json.dumps({"angle_deg": angle}),
                )
                return self.send_json(202, {
                    "sent": True, "servo": servo, "angle_deg": angle,
                    "limits_deg": limits, "confirmed": False,
                    "message": "Comando enviado; aguarde confirmação do dispositivo.",
                })

            if path == "/v1/admin/scale/tare":
                self.require_token("admin")
                with connect_db() as db:
                    active_session = active_station_session(db)
                if active_session:
                    raise APIError(409, "station_process_active")
                if not mqtt_bridge or not mqtt_bridge.current_state().get("connected"):
                    raise APIError(503, "esp32_or_mqtt_offline")
                mqtt_bridge.publish("cirvalt/v1/{}/scale/tare/set".format(STATION_ID), "TARE")
                return self.send_json(202, {
                    "sent": True,
                    "message": "Tara enviada; aguarde confirmação do ESP32.",
                })

            if path == "/v1/station/display-status":
                with connect_db() as db:
                    active = db.execute(
                        "SELECT 1 FROM local_sessions WHERE station_id=? AND state IN "
                        "('reserved','item_present','evaluating','accepted','rejected',"
                        "'awaiting_removal','collecting','fault') LIMIT 1", (STATION_ID,)
                    ).fetchone()
                    if active:
                        return self.send_json(200, {"state": "occupied"})
                    submitted_code = body.get("code")
                    if not submitted_code:
                        return self.send_json(200, {"state": "free"})
                    digest = code_digest(submitted_code)
                    if digest is None:
                        raise APIError(400, "display_code_invalid")
                    row = db.execute(
                        "SELECT claimed_at,expires_at FROM local_access_codes "
                        "WHERE code_hash=? AND station_id=?", (digest, STATION_ID)
                    ).fetchone()
                if row is None:
                    return self.send_json(200, {"state": "refresh"})
                if row["claimed_at"]:
                    return self.send_json(200, {"state": "refresh"})
                if row["expires_at"] <= now_utc():
                    return self.send_json(200, {"state": "refresh"})
                return self.send_json(200, {"state": "waiting"})

            if path == "/v1/admin/access-codes":
                self.require_token("admin")
                station_id = body.get("station_id", STATION_ID)
                user_ref = body.get("user_ref")
                ttl = body.get("ttl_minutes", 15)
                if station_id != STATION_ID:
                    raise APIError(400, "unknown_station")
                if not valid_id(user_ref):
                    raise APIError(400, "invalid_user_ref")
                if not isinstance(ttl, int) or ttl < 1 or ttl > 24 * 60:
                    raise APIError(400, "invalid_ttl_minutes")
                plaintext = new_code()
                digest = code_digest(plaintext)
                expires = (datetime.datetime.now(datetime.timezone.utc) +
                           datetime.timedelta(minutes=ttl)).isoformat(
                               timespec="seconds").replace("+00:00", "Z")
                with connect_db() as db:
                    db.execute(
                        "INSERT INTO local_access_codes(code_hash,station_id,user_ref,"
                        "expires_at,created_at) VALUES(?,?,?,?,?)",
                        (digest, station_id, user_ref, expires, now_utc())
                    )
                return self.send_json(201, {
                    "code": plaintext, "station_id": station_id,
                    "expires_at": expires, "uses": 1,
                })

            if path == "/v1/station/display-code":
                ttl_seconds = 60
                user_ref = "p01-local-" + uuid.uuid4().hex[:12]
                plaintext = new_code()
                digest = code_digest(plaintext)
                issued_at = datetime.datetime.now(datetime.timezone.utc).replace(
                    microsecond=0
                )
                created_at = issued_at.isoformat(timespec="seconds").replace(
                    "+00:00", "Z"
                )
                expires = (issued_at + datetime.timedelta(seconds=ttl_seconds)).isoformat(
                    timespec="seconds"
                ).replace("+00:00", "Z")
                with connect_db() as db:
                    db.execute("BEGIN IMMEDIATE")
                    active = db.execute(
                        "SELECT 1 FROM local_sessions WHERE station_id=? AND state IN "
                        "('reserved','item_present','evaluating','accepted','rejected',"
                        "'awaiting_removal','collecting','fault') LIMIT 1", (STATION_ID,)
                    ).fetchone()
                    if active:
                        db.rollback()
                        raise APIError(409, "station_occupied")
                    # Only the most recently displayed, unclaimed station code remains usable.
                    db.execute(
                        "UPDATE local_access_codes SET expires_at=? WHERE station_id=? "
                        "AND claimed_at IS NULL AND expires_at>?",
                        (now_utc(), STATION_ID, now_utc())
                    )
                    db.execute(
                        "INSERT INTO local_access_codes(code_hash,station_id,user_ref,"
                        "expires_at,created_at) VALUES(?,?,?,?,?)",
                        (digest, STATION_ID, user_ref, expires, created_at)
                    )
                    db.commit()
                platform_code = platform_request(
                    "/v1/station/code", "POST",
                    {"code": plaintext, "ttl_seconds": ttl_seconds}, timeout=3,
                )
                return self.send_json(201, {
                    "code": plaintext, "station_id": STATION_ID,
                    "expires_at": expires, "uses": 1,
                    "expires_in_seconds": ttl_seconds,
                    "platform_synced": bool(platform_code and platform_code[0] in (200, 201)),
                })

            if path == "/v1/sessions/claim":
                # The one-use code is the participant-facing credential.
                # Claiming from the same-origin UI must not expose device secrets.
                code = body.get("code")
                request_id = body.get("request_id")
                station_id = body.get("station_id", STATION_ID)
                if station_id != STATION_ID:
                    raise APIError(400, "unknown_station")
                try:
                    request_id = str(uuid.UUID(request_id))
                except (ValueError, TypeError, AttributeError):
                    raise APIError(400, "invalid_request_id")
                user_ref = verify_platform_claim(body, station_id, code, request_id)
                digest = code_digest(code)
                if digest is None:
                    raise APIError(404, "code_unavailable")
                with connect_db() as db:
                    db.execute("BEGIN IMMEDIATE")
                    existing_request = db.execute(
                        "SELECT claimed_session_id FROM local_access_codes "
                        "WHERE claim_request_id=?", (request_id,)
                    ).fetchone()
                    if existing_request and existing_request["claimed_session_id"]:
                        row = db.execute(
                            "SELECT session_id,station_id,user_ref,state,created_at "
                            "FROM local_sessions WHERE session_id=?",
                            (existing_request["claimed_session_id"],)
                        ).fetchone()
                        if row is None or row["user_ref"] != user_ref:
                            db.rollback()
                            raise APIError(409, "code_already_claimed")
                        db.commit()
                        return self.send_json(200, {
                            "session": dict(row), "idempotent_replay": True,
                        })

                    active = db.execute(
                        "SELECT session_id FROM local_sessions WHERE station_id=? "
                        "AND state IN ('reserved','item_present','evaluating','accepted',"
                        "'rejected','awaiting_removal','collecting','fault') LIMIT 1",
                        (station_id,)
                    ).fetchone()
                    if active:
                        db.rollback()
                        raise APIError(409, "station_has_active_session")
                    row = db.execute(
                        "SELECT user_ref FROM local_access_codes WHERE code_hash=? "
                        "AND station_id=? AND claimed_at IS NULL AND expires_at>?",
                        (digest, station_id, now_utc())
                    ).fetchone()
                    if row is None:
                        db.rollback()
                        raise APIError(404, "code_unavailable")
                    if (row["user_ref"] != user_ref and
                            not row["user_ref"].startswith("p01-local-")):
                        db.rollback()
                        raise APIError(409, "code_identity_conflict")
                    session_id = str(uuid.uuid4())
                    timestamp = now_utc()
                    # Insert the referenced session before updating the access-code
                    # foreign key. Both writes remain atomic under BEGIN IMMEDIATE.
                    db.execute(
                        "INSERT INTO local_sessions(session_id,station_id,user_ref,state,"
                        "authorization_ref,created_at,updated_at) "
                        "VALUES(?,?,?,'reserved',?,?,?)",
                        (session_id, station_id, user_ref, digest,
                         timestamp, timestamp)
                    )
                    changed = db.execute(
                        "UPDATE local_access_codes SET claimed_at=?,claim_request_id=?,"
                        "claimed_session_id=? WHERE code_hash=? AND claimed_at IS NULL",
                        (timestamp, request_id, session_id, digest)
                    ).rowcount
                    if changed != 1:
                        db.rollback()
                        raise APIError(409, "code_already_claimed")
                    db.commit()
                return self.send_json(201, {
                    "session": {
                        "session_id": session_id, "station_id": station_id,
                        "user_ref": user_ref, "state": "reserved",
                        "created_at": timestamp,
                    },
                    "idempotent_replay": False,
                })

            if path.startswith("/v1/sessions/") and path.endswith("/transition"):
                self.require_token("device")
                session_id = path.split("/")[-2]
                try:
                    session_id = str(uuid.UUID(session_id))
                except (ValueError, AttributeError):
                    raise APIError(400, "invalid_session_id")
                target = body.get("state")
                transitions = {
                    "reserved": {"item_present", "cancelled", "fault"},
                    "item_present": {"evaluating", "cancelled", "fault"},
                    "evaluating": {"accepted", "rejected", "fault"},
                    "accepted": {"collecting", "fault"},
                    "rejected": {"awaiting_removal", "fault"},
                    "awaiting_removal": {"complete", "fault"},
                    "collecting": {"confirmed", "fault"},
                    "confirmed": {"complete", "fault"},
                }
                timestamp = body.get("observed_at") or now_utc()
                if not isinstance(timestamp, str) or len(timestamp) > 40:
                    raise APIError(400, "invalid_observed_at")
                with connect_db() as db:
                    db.execute("BEGIN IMMEDIATE")
                    row = db.execute(
                        "SELECT state,station_id FROM local_sessions WHERE session_id=?",
                        (session_id,)
                    ).fetchone()
                    if row is None or row["station_id"] != STATION_ID:
                        db.rollback()
                        raise APIError(404, "session_not_found")
                    if not isinstance(target, str) or target not in transitions.get(row["state"], set()):
                        db.rollback()
                        raise APIError(409, "invalid_state_transition")
                    if target == "confirmed":
                        evidence_rows = db.execute(
                            "SELECT payload_json FROM physical_events WHERE session_id=? "
                            "AND event_type='deposit_confirmed' ORDER BY recorded_at DESC LIMIT 20",
                            (session_id,)
                        ).fetchall()
                        evidence = [json.loads(item["payload_json"]) for item in evidence_rows]
                        if not any(item.get("sensors_confirmed") is True and
                                   item.get("weight_validated") is True for item in evidence):
                            db.rollback()
                            raise APIError(409, "physical_confirmation_required")
                    if target == "complete" and row["state"] == "awaiting_removal":
                        evidence_rows = db.execute(
                            "SELECT payload_json FROM physical_events WHERE session_id=? "
                            "AND event_type='item_removed' ORDER BY recorded_at DESC LIMIT 20",
                            (session_id,)
                        ).fetchall()
                        evidence = [json.loads(item["payload_json"]) for item in evidence_rows]
                        if not any(item.get("presence_clear") is True for item in evidence):
                            db.rollback()
                            raise APIError(409, "removal_confirmation_required")
                    db.execute(
                        "UPDATE local_sessions SET state=?,updated_at=? WHERE session_id=?",
                        (target, timestamp, session_id)
                    )
                    db.commit()
                return self.send_json(200, {
                    "session_id": session_id, "state": target,
                    "physical_actuation": False,
                })

            if path == "/v1/evaluations":
                self.require_token("device")
                evaluation_id = body.get("evaluation_id")
                session_id = body.get("session_id")
                try:
                    evaluation_id = str(uuid.UUID(evaluation_id))
                    session_id = str(uuid.UUID(session_id))
                except (ValueError, TypeError, AttributeError):
                    raise APIError(400, "invalid_id")
                model_status = body.get("model_status", "unknown")
                decision = body.get("decision", "pending")
                confidence = body.get("confidence")
                if (not isinstance(model_status, str) or model_status not in MODEL_STATUSES or
                        not isinstance(decision, str) or decision not in DECISIONS):
                    raise APIError(400, "invalid_evaluation")
                if confidence is not None and (
                        not isinstance(confidence, (int, float)) or
                        isinstance(confidence, bool) or confidence < 0 or confidence > 1):
                    raise APIError(400, "invalid_confidence")
                material = body.get("material")
                model_version = body.get("model_version")
                if material is not None and (not isinstance(material, str) or len(material) > 120):
                    raise APIError(400, "invalid_material")
                if model_version is not None and (
                        not isinstance(model_version, str) or len(model_version) > 120):
                    raise APIError(400, "invalid_model_version")
                result = json_safe(body.get("result", {}))
                with connect_db() as db:
                    if not db.execute(
                            "SELECT 1 FROM local_sessions WHERE session_id=? AND station_id=?",
                            (session_id, STATION_ID)).fetchone():
                        raise APIError(404, "session_not_found")
                    try:
                        db.execute(
                            "INSERT INTO evaluations(evaluation_id,session_id,model_version,"
                            "model_status,material,confidence,decision,result_json,created_at) "
                            "VALUES(?,?,?,?,?,?,?,?,?)",
                            (evaluation_id, session_id, model_version, model_status,
                             material, confidence, decision, result, now_utc())
                        )
                    except sqlite3.IntegrityError:
                        raise APIError(409, "evaluation_id_conflict")
                return self.send_json(201, {
                    "stored": True, "evaluation_id": evaluation_id,
                    "decision_is_actuation": False,
                })

            if path == "/v1/events":
                self.require_token("device")
                try:
                    event_id = str(uuid.UUID(body.get("event_id")))
                    session_id = str(uuid.UUID(body.get("session_id")))
                except (ValueError, TypeError, AttributeError):
                    raise APIError(400, "invalid_id")
                station_id = body.get("station_id", STATION_ID)
                event_type = body.get("event_type")
                sequence = body.get("sequence")
                occurred_at = body.get("occurred_at")
                payload = body.get("payload", {})
                if (station_id != STATION_ID or not isinstance(event_type, str) or
                        event_type not in EVENT_TYPES):
                    raise APIError(400, "invalid_event")
                if sequence is not None and (
                        not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 0):
                    raise APIError(400, "invalid_sequence")
                if not isinstance(occurred_at, str) or len(occurred_at) > 40:
                    raise APIError(400, "invalid_occurred_at")
                if not isinstance(payload, dict):
                    raise APIError(400, "payload_object_required")
                encoded = json_safe(payload)
                with connect_db() as db:
                    if not db.execute(
                            "SELECT 1 FROM local_sessions WHERE session_id=? AND station_id=?",
                            (session_id, station_id)).fetchone():
                        raise APIError(404, "session_not_found")
                    prior = db.execute(
                        "SELECT station_id,session_id,event_type,sequence,occurred_at,payload_json "
                        "FROM physical_events WHERE event_id=?", (event_id,)
                    ).fetchone()
                    if prior:
                        same = (
                            prior["station_id"] == station_id and
                            prior["session_id"] == session_id and
                            prior["event_type"] == event_type and
                            prior["sequence"] == sequence and
                            prior["occurred_at"] == occurred_at and
                            prior["payload_json"] == encoded
                        )
                        if not same:
                            raise APIError(409, "event_id_conflict")
                        return self.send_json(200, {
                            "stored": True, "duplicate": True, "event_id": event_id,
                        })
                    try:
                        db.execute(
                            "INSERT INTO physical_events(event_id,station_id,session_id,"
                            "event_type,sequence,occurred_at,recorded_at,payload_json) "
                            "VALUES(?,?,?,?,?,?,?,?)",
                            (event_id, station_id, session_id, event_type, sequence,
                             occurred_at, now_utc(), encoded)
                        )
                    except sqlite3.IntegrityError:
                        raise APIError(409, "event_sequence_conflict")
                return self.send_json(201, {
                    "stored": True, "duplicate": False, "event_id": event_id,
                    "sync_state": "queued",
                })

            if path == "/v1/device-messages":
                self.require_token("device")
                try:
                    message_id = str(uuid.UUID(body.get("message_id")))
                except (ValueError, TypeError, AttributeError):
                    raise APIError(400, "invalid_message_id")
                source = body.get("source")
                payload = body.get("payload")
                if source not in SOURCES or not isinstance(payload, dict):
                    raise APIError(400, "invalid_device_message")
                encoded = json_safe(payload)
                with connect_db() as db:
                    try:
                        db.execute(
                            "INSERT INTO device_messages(message_id,station_id,source,"
                            "received_at,payload_json) VALUES(?,?,?,?,?)",
                            (message_id, STATION_ID, source, now_utc(), encoded)
                        )
                    except sqlite3.IntegrityError:
                        return self.send_json(200, {
                            "stored": True, "duplicate": True, "message_id": message_id,
                        })
                return self.send_json(201, {
                    "stored": True, "duplicate": False, "message_id": message_id,
                })

            raise APIError(404, "not_found")
        except APIError as exc:
            self.send_json(exc.status, {"error": exc.code})
        except ValueError as exc:
            self.send_json(400, {"error": str(exc)})
        except Exception:
            self.send_json(500, {"error": "internal_error"})


# CIRVALT-MODULE: CV-P01-CORE-SERVER-LIFECYCLE-dd0a6793-6a9d-4d9b-8acf-f433b489006f | core server lifecycle
class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


# CIRVALT-MODULE: CV-P01-CORE-ENTRYPOINT-e35bc7ec-4192-42fa-b254-8a21c6a75e43 | core entrypoint
def main():
    global mqtt_bridge
    if not DEVICE_TOKEN or not ADMIN_TOKEN:
        raise SystemExit("Both device and admin tokens must be configured.")
    initialize()
    mqtt_bridge = MQTTBridge(load_mqtt_config, write_station_channel, STATION_ID)
    server = Server((BIND, PORT), Handler)
    if PLATFORM_URL and PLATFORM_TOKEN:
        threading.Thread(target=platform_sync_loop, name="cirvalt-platform-sync", daemon=True).start()
    print("CIRVALT CORE listening on {}:{} station={}".format(
        BIND, PORT, STATION_ID
    ), flush=True)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        if mqtt_bridge:
            mqtt_bridge.close()


if __name__ == "__main__":
    main()
