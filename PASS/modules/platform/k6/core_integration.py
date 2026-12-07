# CIRVALT MODULE
# ID: CV-P01-PASS-528924d0-fc37-4e9d-9961-0877111d365d
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/k6/core_integration.py
# CIRVALT MODULE: CV-PASS-SECTION-cd206d24-c5cb-4e18-8594-da6e6ebaef0d | Responsabilidade: PASS/modules/platform/k6/core_integration.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Real local Platform/PostgreSQL ↔ Core integration using disposable fixtures.

Requires the isolated cirvalt_p01_k6 DB, migrated platform schema and the local
private platform env file. All Core state is held in a temporary SQLite file.
No request reaches the physical station.
"""
import base64
import hashlib
import hmac
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from http.cookiejar import CookieJar
from pathlib import Path

import psycopg
from psycopg.conninfo import conninfo_to_dict, make_conninfo


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
PLATFORM_DIR = HERE.parent
CORE_ENTRY = REPO / "CORE" / "modules" / "station" / "runtime" / "server.py"
SITE_DIR = REPO.parent / "Cirvalt" / "IMPACT" / "site"
ENV_FILE = REPO / "PASS" / "legacy" / "platform" / ".env.local"


def read_private_env():
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        name, separator, value = line.partition("=")
        if separator:
            os.environ.setdefault(name, value)
    values = os.environ
    dsn = conninfo_to_dict(values["CIRVALT_DATABASE_URL"])
    if dsn.get("dbname") != "cirvalt_p01":
        raise RuntimeError("expected the normal private platform DB config")
    dsn["dbname"] = "cirvalt_p01_k6"
    return make_conninfo(**dsn)


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def call(url, data=None, headers=None, opener=None):
    request = urllib.request.Request(
        url, data=None if data is None else json.dumps(data).encode(),
        headers={"Content-Type": "application/json", **(headers or {})},
        method="GET" if data is None else "POST",
    )
    open_url = opener.open if opener else urllib.request.urlopen
    try:
        with open_url(request, timeout=8) as response:
            raw = response.read()
            return response.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as error:
        raw = error.read()
        try:
            body = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            body = {}
        return error.code, body


def wait_health(url, process):
    for _ in range(100):
        if process.poll() is not None:
            raise RuntimeError("temporary service exited during startup")
        try:
            status, body = call(url)
            if status == 200 and body.get("status") == "ok":
                return
        except (OSError, TimeoutError):
            pass
        time.sleep(0.1)
    raise RuntimeError("temporary service did not become healthy")


def main():
    db_url = read_private_env()
    if not SITE_DIR.is_dir():
        raise RuntimeError("sibling CIRVALT site/ is unavailable")
    with psycopg.connect(db_url) as db:
        baseline_users = db.execute("SELECT count(*) FROM users").fetchone()[0]
        if baseline_users != 1000:
            raise RuntimeError("fixture DB must contain exactly the 1,000 K6 seed users")

    core_port, platform_port = free_port(), free_port()
    core_url = f"http://127.0.0.1:{core_port}"
    platform_url = f"http://127.0.0.1:{platform_port}"
    admin_token, device_token = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
    base_env = os.environ.copy()
    base_env.update({
        "CIRVALT_CORE_DATA_DIR": "",
        "CIRVALT_CORE_BIND": "127.0.0.1",
        "CIRVALT_CORE_PORT": str(core_port),
        "CIRVALT_CORE_STATION_ID": "one-p01",
        "CIRVALT_CORE_ADMIN_TOKEN": admin_token,
        "CIRVALT_CORE_DEVICE_TOKEN": device_token,
        "CIRVALT_CORE_PLATFORM_CLAIM_KEY": base_env["CIRVALT_CORE_CLAIM_KEY_B64"],
    })
    app_env = base_env.copy()
    app_env.update({
        "CIRVALT_DATABASE_URL": db_url,
        "CIRVALT_SITE_DIR": str(SITE_DIR),
        "CIRVALT_TRUSTED_HOSTS": "localhost,127.0.0.1",
        "CIRVALT_PUBLIC_ORIGINS": f"{platform_url},http://localhost:{platform_port}",
        "CIRVALT_COOKIE_SECURE": "0",
        "CIRVALT_CORE_URL": core_url,
    })

    with tempfile.TemporaryDirectory(prefix="cirvalt-core-integration-") as temp_dir:
        base_env["CIRVALT_CORE_DATA_DIR"] = temp_dir
        core = subprocess.Popen(
            [sys.executable, str(CORE_ENTRY)], cwd=REPO, env=base_env,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        app = None
        email = f"integration-{secrets.token_hex(8)}@example.com"
        fingerprint = hmac.new(
            base64.urlsafe_b64decode(app_env["CIRVALT_EMAIL_FINGERPRINT_KEY_B64"]),
            email.encode(), hashlib.sha256,
        ).digest()
        try:
            wait_health(core_url + "/healthz", core)
            app = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "PASS.modules.platform.app:app",
                 "--host", "127.0.0.1", "--port", str(platform_port), "--no-access-log"],
                cwd=REPO, env=app_env, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            wait_health(platform_url + "/healthz", app)

            jar = CookieJar()
            opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
            status, boot = call(platform_url + "/v1/csrf", opener=opener)
            assert status == 200 and boot.get("csrf_token")
            csrf = boot["csrf_token"]
            status, account_data = call(
                platform_url + "/v1/accounts",
                {"display_name": "Integração K6 sintética", "email": email,
                 "password": "Synthetic-Integration-2026!", "ranking_opt_in": False,
                 "privacy_acknowledged": True},
                {"Origin": platform_url, "X-CSRF-Token": csrf}, opener,
            )
            assert status == 201, f"synthetic account creation failed: {status}"
            user_id = account_data["account"]["id"]
            status, refreshed = call(platform_url + "/v1/csrf", opener=opener)
            assert status == 200
            csrf = refreshed["csrf_token"]
            cookie = "; ".join(f"{c.name}={c.value}" for c in jar)
            auth_headers = {
                "Origin": platform_url, "X-CSRF-Token": csrf, "Cookie": cookie,
            }

            status, issued = call(
                core_url + "/v1/admin/access-codes",
                {"station_id": "one-p01", "user_ref": user_id, "ttl_minutes": 15},
                {"Authorization": f"Bearer {admin_token}"},
            )
            assert status == 201, "temporary Core could not issue test access code"
            race_code = issued["code"]
            request_ids = [str(uuid.uuid4()), str(uuid.uuid4())]

            # Prove the disposable Core accepts the exact signed assertion contract
            # before putting the Platform route into a concurrency race.
            diagnostic_code = race_code
            diagnostic_request_id = str(uuid.uuid4())
            issued_at = str(int(time.time()))
            code_hash = hashlib.sha256(diagnostic_code.encode("ascii")).hexdigest()
            canonical = "\n".join(("v1", "one-p01", user_id,
                                    diagnostic_request_id, code_hash, issued_at))
            claim_key = base64.urlsafe_b64decode(app_env["CIRVALT_CORE_CLAIM_KEY_B64"])
            signature = hmac.new(claim_key, canonical.encode(), hashlib.sha256).hexdigest()
            direct_status, direct_data = call(
                core_url + "/v1/sessions/claim",
                {"code": diagnostic_code, "request_id": diagnostic_request_id,
                 "station_id": "one-p01", "user_ref": user_id,
                 "platform_issued_at": issued_at, "platform_signature": signature},
            )
            assert direct_status == 201, f"temporary Core claim contract failed: {direct_status} {direct_data}"
            direct_session = direct_data["session"]["session_id"]
            status, _ = call(
                core_url + f"/v1/sessions/{direct_session}/transition",
                {"state": "cancelled"}, {"Authorization": f"Bearer {device_token}"},
            )
            assert status == 200

            status, issued = call(
                core_url + "/v1/admin/access-codes",
                {"station_id": "one-p01", "user_ref": user_id, "ttl_minutes": 15},
                {"Authorization": f"Bearer {admin_token}"},
            )
            assert status == 201
            race_code = issued["code"]

            def claim(request_id):
                return call(
                    platform_url + "/v1/participation/claim",
                    {"code": race_code, "request_id": request_id}, auth_headers,
                )

            with ThreadPoolExecutor(max_workers=2) as workers:
                race = list(workers.map(claim, request_ids))
            accepted = [(request_ids[i], body) for i, (status, body) in enumerate(race)
                        if status == 200]
            rejected = [status for status, _ in race if status != 200]
            assert len(accepted) == 1 and len(rejected) == 1 and rejected[0] == 409, \
                f"one-time claim race was not atomic: {race}"
            winner_id, first = accepted[0]
            assert first["session"]["state"] == "reserved"

            replay_status, replay = claim(winner_id)
            assert replay_status == 200 and replay["session"]["session_id"] == first["session"]["session_id"]

            session_id = first["session"]["session_id"]
            status, _ = call(
                core_url + f"/v1/sessions/{session_id}/transition",
                {"state": "cancelled"}, {"Authorization": f"Bearer {device_token}"},
            )
            assert status == 200, "temporary session cleanup transition failed"
            reused_status, _ = claim(str(uuid.uuid4()))
            assert reused_status == 404, "a consumed one-time code was accepted again"

            status, ui_code = call(
                core_url + "/v1/admin/access-codes",
                {"station_id": "one-p01", "user_ref": user_id, "ttl_minutes": 15},
                {"Authorization": f"Bearer {admin_token}"},
            )
            assert status == 201
            ui_claim_status, ui_claim = call(
                platform_url + "/v1/participation/claim",
                {"code": f"{ui_code['code'][:3]}-{ui_code['code'][3:]}",
                 "request_id": str(uuid.uuid4())}, auth_headers,
            )
            assert ui_claim_status == 200 and ui_claim["session"]["state"] == "reserved", \
                "formatted six-digit code failed through the Platform ↔ Core route"

            with psycopg.connect(db_url) as db:
                assert db.execute("SELECT count(*) FROM users").fetchone()[0] == baseline_users + 1
            print("PASS: PostgreSQL signup and authenticated Core code claim")
            print("PASS: concurrent one-use code claim admits one session only")
            print("PASS: same request ID replays the same session; consumed code cannot be claimed again")
            print("PASS: six digits with a display hyphen bind to one temporary station cycle")
        finally:
            if app is not None:
                app.terminate()
                app.wait(timeout=10)
            core.terminate()
            core.wait(timeout=10)
            with psycopg.connect(db_url) as db:
                db.execute("DELETE FROM users WHERE login_key_fingerprint=%s", (fingerprint,))
                remaining = db.execute("SELECT count(*) FROM users").fetchone()[0]
                if remaining != baseline_users:
                    raise RuntimeError("integration fixture account cleanup failed")
            print("Cleanup: isolated K6 fixture restored to its 1,000 seeded users.")


if __name__ == "__main__":
    main()
