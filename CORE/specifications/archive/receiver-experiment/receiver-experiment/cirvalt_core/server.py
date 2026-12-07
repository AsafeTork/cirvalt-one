#!/usr/bin/env python3
# CIRVALT MODULE
# ID: CV-P01-IMPACT-f930cbee-bdde-477c-af12-6cf0565b8a49
# DOMAIN: IMPACT
# PURPOSE: CORE/specifications/archive/receiver-experiment/cirvalt_core/server.py
# CIRVALT MODULE: CV-IMPACT-SECTION-be878059-f685-49a1-9cd3-39b6b53cdfde | Responsabilidade: CORE/specifications/archive/receiver-experiment/cirvalt_core/server.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Small local CIRVALT CORE gateway: authenticated HTTP + bounded WebSocket + SQLite."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import os
import secrets
import signal
import socket
import sqlite3
import struct
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("CIRVALT_DATA_DIR", str(ROOT / "data"))).expanduser()
DB_PATH = DATA_DIR / "cirvalt.sqlite3"
SAMPLES_DIR = DATA_DIR / "samples"
HOST = os.environ.get("CIRVALT_HOST", "0.0.0.0")
PORT = int(os.environ.get("CIRVALT_PORT", "8765"))
TOKEN = os.environ.get("CIRVALT_TOKEN", "")
STORE_CONSENTED_IMAGES = os.environ.get("CIRVALT_STORE_CONSENTED_IMAGES", "0") == "1"
MAX_FRAME_BYTES = 2 * 1024 * 1024
MAX_SAMPLES_BYTES = 512 * 1024 * 1024
MAX_MQTT_BYTES = 4096
MODEL_VERSION = "not-integrated"
LOG = logging.getLogger("cirvalt.core")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        if STORE_CONSENTED_IMAGES:
            SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        with self.connect() as db:
            db.executescript("""
                PRAGMA journal_mode=WAL;
                PRAGMA synchronous=NORMAL;
                CREATE TABLE IF NOT EXISTS frames (
                    id INTEGER PRIMARY KEY,
                    received_at TEXT NOT NULL,
                    seq INTEGER NOT NULL,
                    consent INTEGER NOT NULL,
                    event_id TEXT,
                    label TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    model_version TEXT NOT NULL,
                    lighting TEXT,
                    torch INTEGER,
                    shape_stability TEXT,
                    image_path TEXT,
                    metadata_json TEXT NOT NULL DEFAULT '{}'
                );
                CREATE TABLE IF NOT EXISTS mqtt_messages (
                    id INTEGER PRIMARY KEY,
                    received_at TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    station_id TEXT NOT NULL,
                    payload TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS mqtt_station_time ON mqtt_messages(station_id, received_at);
            """)
            frame_columns = {row["name"] for row in db.execute("PRAGMA table_info(frames)")}
            if "metadata_json" not in frame_columns:
                db.execute("ALTER TABLE frames ADD COLUMN metadata_json TEXT NOT NULL DEFAULT '{}'")

    @staticmethod
    @contextmanager
    def connect() -> Any:
        db = sqlite3.connect(DB_PATH, timeout=5)
        db.row_factory = sqlite3.Row
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def frame(self, metadata: dict[str, Any], image: bytes) -> None:
        prediction = metadata.get("prediction") if isinstance(metadata.get("prediction"), dict) else {}
        event_id = metadata.get("event_id")
        if not isinstance(event_id, str) or len(event_id) > 96:
            event_id = None
        seq = metadata.get("seq")
        if not isinstance(seq, int) or seq < 0:
            raise ValueError("invalid sequence")
        consent = metadata.get("consent") is True
        image_path = self.save_image(image, seq) if consent and STORE_CONSENTED_IMAGES else None
        with self.lock, self.connect() as db:
            db.execute("""INSERT INTO frames
                (received_at,seq,consent,event_id,label,confidence,model_version,lighting,torch,shape_stability,image_path,metadata_json)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", (
                utc_now(), seq, int(consent), event_id, "unknown", 0.0,
                MODEL_VERSION, str(metadata.get("lighting", "unknown"))[:32],
                int(metadata.get("torch") is True), str(metadata.get("shape_stability", "unknown"))[:24], image_path,
                json.dumps(metadata, ensure_ascii=False, separators=(",", ":"))[:16_384],
            ))
            db.execute("DELETE FROM frames WHERE id NOT IN (SELECT id FROM frames ORDER BY id DESC LIMIT 20000)")

    def save_image(self, image: bytes, seq: int) -> str | None:
        try:
            used = sum(p.stat().st_size for p in SAMPLES_DIR.glob("*.jpg") if p.is_file())
            if used + len(image) > MAX_SAMPLES_BYTES:
                return None
            name = f"{int(time.time())}-{seq}-{secrets.token_hex(3)}.jpg"
            path = SAMPLES_DIR / name
            path.write_bytes(image)
            return str(path.relative_to(DATA_DIR))
        except OSError:
            LOG.exception("consented sample could not be stored")
            return None

    def mqtt(self, topic: str, payload: bytes) -> None:
        if len(payload) > MAX_MQTT_BYTES:
            return
        parts = topic.split("/")
        if len(parts) != 4 or parts[:2] != ["cirvalt", "v1"] or parts[3] not in {
            "availability", "telemetry", "presence", "event", "ack"
        }:
            return
        station_id, kind = parts[2], parts[3]
        if not station_id or len(station_id) > 32:
            return
        try:
            decoded = json.loads(payload.decode("utf-8"))
            if not isinstance(decoded, dict):
                return
        except (UnicodeDecodeError, json.JSONDecodeError):
            return
        compact = json.dumps(decoded, ensure_ascii=False, separators=(",", ":"))
        with self.lock, self.connect() as db:
            db.execute("INSERT INTO mqtt_messages(received_at,topic,kind,station_id,payload) VALUES(?,?,?,?,?)",
                       (utc_now(), topic, kind, station_id, compact))
            db.execute("DELETE FROM mqtt_messages WHERE id NOT IN (SELECT id FROM mqtt_messages ORDER BY id DESC LIMIT 20000)")

    def state(self) -> dict[str, Any]:
        with self.lock, self.connect() as db:
            frames = db.execute("SELECT COUNT(*) n, MAX(received_at) latest FROM frames").fetchone()
            stations = db.execute("""SELECT station_id,
                MAX(received_at) latest,
                COUNT(DISTINCT CASE WHEN kind='ack' AND json_extract(payload,'$.deposit_confirmed')=1
                    AND COALESCE(json_extract(payload,'$.event_id'),'')<>''
                    THEN json_extract(payload,'$.event_id') END) confirmed,
                SUM(CASE WHEN kind='telemetry' THEN 1 ELSE 0 END) telemetry_count,
                (SELECT payload FROM mqtt_messages m2 WHERE m2.station_id=m.station_id AND m2.kind='availability' ORDER BY id DESC LIMIT 1) availability
                FROM mqtt_messages m GROUP BY station_id ORDER BY latest DESC""").fetchall()
        return {
            "service": "cirvalt-core", "status": "ok", "api_version": 1,
            "model": {"version": MODEL_VERSION, "status": "not_integrated", "default_class": "unknown"},
            "camera": {"frames_received": frames["n"], "last_frame_at": frames["latest"]},
            "mqtt": {"status": mqtt_worker.status, "stations": [
                {"id": s["station_id"], "last_message_at": s["latest"],
                 "availability": parse_json(s["availability"]),
                 "telemetry_messages": s["telemetry_count"],
                 "deposit_confirmations": s["confirmed"]} for s in stations
            ]},
            "policy": {"route": "REVIEW_ONLY", "rewards_enabled": False,
                       "servo_commands_enabled": False, "unverified_materials": "reject"},
            "storage": {"image_storage": "consent_only" if STORE_CONSENTED_IMAGES else "disabled",
                        "sample_limit_bytes": MAX_SAMPLES_BYTES if STORE_CONSENTED_IMAGES else 0},
            "updated_at": utc_now(),
        }


def parse_json(value: str | None) -> Any:
    if not value:
        return None
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return None


class MqttWorker:
    def __init__(self, store: Store) -> None:
        self.store = store
        self.status = "disabled"
        self.client: Any = None
        self.thread: threading.Thread | None = None

    def start(self) -> None:
        host = os.environ.get("CIRVALT_MQTT_HOST", "").strip()
        if not host:
            self.status = "not_configured"
            return
        try:
            import paho.mqtt.client as mqtt  # Optional, isolated in CORE/venv.
        except ImportError:
            self.status = "dependency_missing"
            LOG.warning("MQTT is configured but paho-mqtt is not installed in this venv")
            return
        self.status = "connecting"
        client_id = os.environ.get("CIRVALT_MQTT_CLIENT_ID", "cirvalt-core-notebook")[:64]
        try:
            client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)
        except (AttributeError, TypeError):
            client = mqtt.Client(client_id=client_id)
        user = os.environ.get("CIRVALT_MQTT_USERNAME")
        password = os.environ.get("CIRVALT_MQTT_PASSWORD")
        if user:
            client.username_pw_set(user, password)
        if os.environ.get("CIRVALT_MQTT_TLS", "1") == "1":
            client.tls_set()
        client.reconnect_delay_set(min_delay=2, max_delay=60)

        def connected(c: Any, _userdata: Any, _flags: Any, reason: Any, *_extra: Any) -> None:
            code = getattr(reason, "value", reason)
            if int(code) == 0:
                self.status = "connected"
                c.subscribe("cirvalt/v1/+/availability", qos=1)
                c.subscribe("cirvalt/v1/+/telemetry", qos=1)
                c.subscribe("cirvalt/v1/+/presence", qos=1)
                c.subscribe("cirvalt/v1/+/event", qos=1)
                c.subscribe("cirvalt/v1/+/ack", qos=1)
            else:
                self.status = "connection_error"

        def disconnected(_c: Any, _userdata: Any, *_args: Any) -> None:
            self.status = "disconnected"

        def message(_c: Any, _userdata: Any, msg: Any) -> None:
            self.store.mqtt(msg.topic, bytes(msg.payload))

        client.on_connect = connected
        client.on_disconnect = disconnected
        client.on_message = message
        self.client = client
        self.thread = threading.Thread(target=self._run, name="cirvalt-mqtt", daemon=True)
        self.thread.start()

    def _run(self) -> None:
        try:
            self.client.connect(os.environ["CIRVALT_MQTT_HOST"], int(os.environ.get("CIRVALT_MQTT_PORT", "8883")), 25)
            self.client.loop_forever(retry_first_connection=True)
        except Exception:
            self.status = "connection_error"
            LOG.exception("MQTT connection failed")

    def stop(self) -> None:
        if self.client is not None:
            try:
                self.client.disconnect()
            except Exception:
                pass


class ReusableHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 32


def read_exact(stream: Any, size: int) -> bytes:
    result = bytearray()
    while len(result) < size:
        chunk = stream.read(size - len(result))
        if not chunk:
            raise EOFError
        result.extend(chunk)
    return bytes(result)


def send_ws(sock: socket.socket, opcode: int, body: bytes) -> None:
    size = len(body)
    header = bytearray([0x80 | (opcode & 0x0F)])
    if size < 126:
        header.append(size)
    elif size <= 65535:
        header.append(126)
        header.extend(struct.pack("!H", size))
    else:
        header.append(127)
        header.extend(struct.pack("!Q", size))
    sock.sendall(bytes(header) + body)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "CIRVALT-CORE/1"
    store: Store

    def log_message(self, fmt: str, *args: Any) -> None:
        LOG.info("%s - %s", self.client_address[0], fmt % args)

    def authorized(self) -> bool:
        value = self.headers.get("Authorization", "")
        candidate = value[7:] if value.startswith("Bearer ") else ""
        return bool(TOKEN) and hmac.compare_digest(candidate.encode(), TOKEN.encode())

    def respond(self, code: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
        self.close_connection = True
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/healthz":
            self.respond(200, {"status": "ok", "service": "cirvalt-core"})
            return
        if path == "/api/state":
            if not self.authorized():
                self.respond(401, {"error": "unauthorized"})
                return
            self.respond(200, self.store.state())
            return
        if path == "/ws/frame":
            self.websocket()
            return
        self.respond(404, {"error": "not_found"})

    def websocket(self) -> None:
        if not self.authorized():
            self.respond(401, {"error": "unauthorized"})
            return
        if self.headers.get("Upgrade", "").lower() != "websocket" or "upgrade" not in self.headers.get("Connection", "").lower():
            self.respond(426, {"error": "websocket_required"})
            return
        key = self.headers.get("Sec-WebSocket-Key", "")
        if self.headers.get("Sec-WebSocket-Version") != "13" or len(key) > 64:
            self.respond(400, {"error": "invalid_websocket_handshake"})
            return
        accept = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
        self.send_response(101, "Switching Protocols")
        self.send_header("Upgrade", "websocket")
        self.send_header("Connection", "Upgrade")
        self.send_header("Sec-WebSocket-Accept", accept)
        self.end_headers()
        self.wfile.flush()
        self.connection.settimeout(35)
        while True:
            try:
                head = read_exact(self.rfile, 2)
                fin, opcode = bool(head[0] & 0x80), head[0] & 0x0F
                masked, size = bool(head[1] & 0x80), head[1] & 0x7F
                if not fin or not masked:
                    send_ws(self.connection, 8, struct.pack("!H", 1003))
                    return
                if size == 126:
                    size = struct.unpack("!H", read_exact(self.rfile, 2))[0]
                elif size == 127:
                    size = struct.unpack("!Q", read_exact(self.rfile, 8))[0]
                if size > MAX_FRAME_BYTES + 16_384:
                    send_ws(self.connection, 8, struct.pack("!H", 1009))
                    return
                mask = read_exact(self.rfile, 4)
                body = bytearray(read_exact(self.rfile, size))
                for i in range(size):
                    body[i] ^= mask[i & 3]
                if opcode == 8:
                    send_ws(self.connection, 8, bytes(body[:125]))
                    return
                if opcode == 9:
                    send_ws(self.connection, 10, bytes(body[:125]))
                    continue
                if opcode != 2 or len(body) < 4:
                    send_ws(self.connection, 8, struct.pack("!H", 1003))
                    return
                meta_size = struct.unpack("!H", body[:2])[0]
                if meta_size == 0 or meta_size > 16_384 or len(body) <= meta_size + 2:
                    send_ws(self.connection, 8, struct.pack("!H", 1007))
                    return
                try:
                    metadata = json.loads(body[2:2 + meta_size].decode("utf-8"))
                    if not isinstance(metadata, dict):
                        raise ValueError("metadata must be an object")
                    image = bytes(body[2 + meta_size:])
                    if not image.startswith(b"\xff\xd8\xff") or not image.endswith(b"\xff\xd9"):
                        raise ValueError("invalid JPEG")
                    if len(image) > MAX_FRAME_BYTES:
                        raise ValueError("JPEG too large")
                    self.store.frame(metadata, image)
                    ack = {"ack": metadata["seq"], "class": "unknown", "confidence": 0.0,
                           "model_version": MODEL_VERSION, "route": "REVIEW_ONLY", "latency_ms": 0}
                    send_ws(self.connection, 1, json.dumps(ack, separators=(",", ":")).encode())
                except (ValueError, KeyError, TypeError, json.JSONDecodeError, UnicodeDecodeError) as exc:
                    LOG.info("rejected frame packet: %s", exc)
                    send_ws(self.connection, 8, struct.pack("!H", 1007))
                    return
            except (EOFError, TimeoutError, socket.timeout, ConnectionError, OSError):
                return


def validate_config() -> None:
    if not TOKEN:
        raise SystemExit("CIRVALT_TOKEN is required; create a local token of at least 24 characters")
    if len(TOKEN) < 24:
        raise SystemExit("CIRVALT_TOKEN must contain at least 24 characters")
    if not (1 <= PORT <= 65535):
        raise SystemExit("CIRVALT_PORT must be between 1 and 65535")


def main() -> None:
    global mqtt_worker
    logging.basicConfig(level=os.environ.get("CIRVALT_LOG_LEVEL", "INFO"),
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    validate_config()
    store = Store()
    mqtt_worker = MqttWorker(store)
    mqtt_worker.start()
    Handler.store = store
    httpd = ReusableHTTPServer((HOST, PORT), Handler)
    LOG.info("CORE local API listening on %s:%s; data=%s; images=%s", HOST, PORT, DATA_DIR,
             "consent-limited" if STORE_CONSENTED_IMAGES else "disabled")
    try:
        httpd.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
        mqtt_worker.stop()


mqtt_worker: MqttWorker


if __name__ == "__main__":
    main()
