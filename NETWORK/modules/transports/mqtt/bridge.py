# CIRVALT MODULE
# ID: CV-P01-NETWORK-1c6bd45e-8445-4da7-92c4-edbeaf275847
# DOMAIN: NETWORK
# PURPOSE: NETWORK/modules/transports/mqtt/bridge.py
# CIRVALT MODULE: CV-NETWORK-SECTION-bf27bdf2-5851-4106-8bb7-e44fe0c7b19a | Responsabilidade: NETWORK/modules/transports/mqtt/bridge.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Small MQTT 3.1.1 client for the offline-first station CORE (stdlib only)."""
import json
import socket
import ssl
import struct
import threading
import time
from datetime import datetime, timezone


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def field(value):
    raw = str(value).encode("utf-8")
    if len(raw) > 65535:
        raise ValueError("mqtt_field_too_long")
    return struct.pack("!H", len(raw)) + raw


def packet(kind, body, flags=0):
    remaining = len(body)
    encoded = bytearray()
    while True:
        digit = remaining % 128
        remaining //= 128
        if remaining:
            digit |= 0x80
        encoded.append(digit)
        if not remaining:
            break
    return bytes([(kind << 4) | flags]) + bytes(encoded) + body


def connect_packet(config, client_id):
    username = config.get("username") or ""
    password = config.get("password") or ""
    flags = 0x02 | (0x80 if username else 0) | (0x40 if password else 0)
    body = field("MQTT") + bytes([4, flags]) + struct.pack("!H", 30) + field(client_id)
    if username:
        body += field(username)
    if password:
        body += field(password)
    return packet(1, body)


def open_mqtt(config, client_id):
    host = config["host"]
    port = int(config["port"])
    raw = socket.create_connection((host, port), timeout=5)
    raw.settimeout(5)
    sock = ssl.create_default_context().wrap_socket(raw, server_hostname=host) if config.get("tls") else raw
    sock.sendall(connect_packet(config, client_id))
    fixed = sock.recv(1)
    if not fixed:
        sock.close()
        raise ConnectionError("broker_closed_connection")
    first = fixed[0]
    multiplier = 1
    remaining = 0
    while True:
        chunk = sock.recv(1)
        if not chunk:
            sock.close()
            raise ConnectionError("broker_closed_connection")
        digit = chunk[0]
        remaining += (digit & 127) * multiplier
        if not digit & 128:
            break
        multiplier *= 128
        if multiplier > 128 ** 4:
            sock.close()
            raise ConnectionError("invalid_mqtt_frame")
    body = bytearray()
    while len(body) < remaining:
        chunk = sock.recv(remaining - len(body))
        if not chunk:
            sock.close()
            raise ConnectionError("broker_closed_connection")
        body.extend(chunk)
    if first >> 4 != 2 or len(body) != 2 or body[1] != 0:
        code = body[1] if len(body) > 1 else -1
        sock.close()
        raise ConnectionError("mqtt_connack_{}".format(code))
    sock.settimeout(0.5)
    return sock


def test_connection(config):
    sock = open_mqtt(config, "cirvalt-p01-test")
    sock.sendall(packet(14, b""))
    sock.close()
    return True


def decode_packet(buffer):
    if len(buffer) < 2:
        return None
    multiplier = 1
    remaining = 0
    index = 1
    while index < len(buffer) and index <= 4:
        digit = buffer[index]
        remaining += (digit & 127) * multiplier
        index += 1
        if not digit & 128:
            if len(buffer) < index + remaining:
                return None
            return (buffer[0] >> 4, buffer[0] & 15,
                    bytes(buffer[index:index + remaining]), index + remaining)
        multiplier *= 128
    return None


class MQTTBridge:
    def __init__(self, config_loader, state_writer, station_id):
        self.config_loader = config_loader
        self.state_writer = state_writer
        self.station_id = station_id
        self.lock = threading.RLock()
        self.wake = threading.Event()
        self.stop_event = threading.Event()
        self.sock = None
        self.buffer = bytearray()
        self.state = {"connected": False, "last_message_at": None, "error": None}
        self.packet_id = 1
        self.last_ping = time.monotonic()
        self.thread = threading.Thread(target=self.run, name="cirvalt-mqtt", daemon=True)
        self.thread.start()

    def update_status(self, connected, error=None):
        with self.lock:
            self.state.update(connected=connected, error=error,
                              changed_at=stamp())
        self.state_writer("mqtt", dict(self.state))

    def current_state(self):
        with self.lock:
            return dict(self.state)

    def reconnect(self):
        self.wake.set()

    def publish(self, topic, payload, retain=False):
        raw = field(topic) + payload.encode("utf-8")
        with self.lock:
            if not self.sock:
                raise ConnectionError("mqtt_bridge_disconnected")
            self.sock.sendall(packet(3, raw, 1 if retain else 0))

    def subscribe(self):
        topic = "cirvalt/v1/{}/#".format(self.station_id)
        with self.lock:
            self.packet_id = (self.packet_id % 65535) + 1
            body = struct.pack("!H", self.packet_id) + field(topic) + b"\x00"
            self.sock.sendall(packet(8, body, 2))

    def close_socket(self):
        with self.lock:
            sock, self.sock = self.sock, None
        if sock:
            try:
                sock.sendall(packet(14, b""))
            except OSError:
                pass
            try:
                sock.close()
            except OSError:
                pass

    def read_available(self):
        with self.lock:
            sock = self.sock
        if not sock:
            return None
        try:
            chunk = sock.recv(8192)
            if not chunk:
                raise ConnectionError("mqtt_connection_closed")
            self.buffer.extend(chunk)
        except socket.timeout:
            pass
        item = decode_packet(self.buffer)
        if item:
            kind, flags, body, used = item
            del self.buffer[:used]
            return kind, flags, body
        return None

    def handle_publish(self, flags, body):
        if len(body) < 2:
            return
        n = struct.unpack("!H", body[:2])[0]
        if len(body) < 2 + n:
            return
        topic = body[2:2 + n].decode("utf-8", "replace")
        offset = 2 + n
        qos = (flags >> 1) & 3
        if qos:
            if len(body) < offset + 2:
                return
            packet_id = body[offset:offset + 2]
            offset += 2
        try:
            payload = json.loads(body[offset:].decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return
        if not isinstance(payload, dict):
            return
        prefix = "cirvalt/v1/{}/".format(self.station_id)
        if not topic.startswith(prefix):
            return
        channel = topic[len(prefix):]
        name = {"availability": "availability", "telemetry": "telemetry",
                "presence": "presence", "led/state": "leds"}.get(channel)
        if not name:
            return
        with self.lock:
            self.state["last_message_at"] = stamp()
        self.state_writer(name, payload)
        if qos == 1:
            with self.lock:
                self.sock.sendall(packet(4, packet_id))

    def run(self):
        while not self.stop_event.is_set():
            config = self.config_loader()
            if not config:
                self.wake.wait(2)
                self.wake.clear()
                continue
            try:
                self.buffer.clear()
                sock = open_mqtt(config, "cirvalt-core-{}".format(self.station_id))
                with self.lock:
                    self.sock = sock
                self.update_status(True, None)
                self.subscribe()
                self.last_ping = time.monotonic()
                while not self.stop_event.is_set() and not self.wake.is_set():
                    now = time.monotonic()
                    if now - self.last_ping >= 20:
                        with self.lock:
                            if self.sock:
                                self.sock.sendall(packet(12, b""))
                        self.last_ping = now
                    item = self.read_available()
                    if item and item[0] == 3:
                        self.handle_publish(item[1], item[2])
            except Exception as exc:
                self.update_status(False, type(exc).__name__)
            finally:
                self.close_socket()
            self.wake.wait(2)
            self.wake.clear()
        self.close_socket()
        self.update_status(False, "stopped")

    def close(self):
        self.stop_event.set()
        self.wake.set()
        self.close_socket()
