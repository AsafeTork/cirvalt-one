# CIRVALT MODULE
# ID: CV-P01-PASS-1a97876a-2da9-4510-9997-5af27aca1277
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/app.py
# CIRVALT MODULE: CV-PASS-SECTION-535c58d2-788b-44e4-b113-f5b535789ae4 | Responsabilidade: PASS/modules/platform/app.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Same-origin participant account API backed by PostgreSQL."""

import base64
import hashlib
import hmac
import ipaddress
import json
import os
import re
import secrets
import subprocess
import threading
import time
import urllib.error
import urllib.request
import uuid
from collections import defaultdict, deque
from contextlib import asynccontextmanager, contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import urlsplit

import psycopg
from psycopg_pool import ConnectionPool, PoolTimeout
from argon2 import PasswordHasher, Type, exceptions as argon_errors
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from psycopg.errors import UniqueViolation
from psycopg.rows import dict_row


DATABASE_URL = os.environ["CIRVALT_DATABASE_URL"]
SITE_DIR = Path(os.environ["CIRVALT_SITE_DIR"]).resolve()
PUBLIC_ORIGINS = {v.strip() for v in os.environ["CIRVALT_PUBLIC_ORIGINS"].split(",") if v.strip()}
TRUSTED_HOSTS = [v.strip() for v in os.environ["CIRVALT_TRUSTED_HOSTS"].split(",") if v.strip()]
COOKIE_SECURE = os.environ.get("CIRVALT_COOKIE_SECURE", "0") == "1"
CORE_URL = os.environ.get("CIRVALT_CORE_URL", "").rstrip("/")
CORE_DEVICE_TOKEN = os.environ.get("CIRVALT_CORE_DEVICE_TOKEN", "")
CORE_ADMIN_TOKEN = os.environ.get("CIRVALT_CORE_ADMIN_TOKEN", "")
ALLOW_LAN_ORIGINS = os.environ.get("CIRVALT_ALLOW_LAN_ORIGINS", "0") == "1"
CORE_CLAIM_KEY = base64.urlsafe_b64decode(os.environ["CIRVALT_CORE_CLAIM_KEY_B64"])
EMAIL_ENCRYPTION_KEY = base64.urlsafe_b64decode(os.environ["CIRVALT_EMAIL_ENCRYPTION_KEY_B64"])
EMAIL_FINGERPRINT_KEY = base64.urlsafe_b64decode(os.environ["CIRVALT_EMAIL_FINGERPRINT_KEY_B64"])
CSRF_PEPPER = base64.urlsafe_b64decode(os.environ["CIRVALT_CSRF_PEPPER_B64"])

if len(CORE_CLAIM_KEY) < 32 or len(EMAIL_ENCRYPTION_KEY) != 32 or len(EMAIL_FINGERPRINT_KEY) < 32 or len(CSRF_PEPPER) < 32:
    raise RuntimeError("CIRVALT platform keys are missing or have invalid lengths")
if not SITE_DIR.is_dir() or not TRUSTED_HOSTS or not PUBLIC_ORIGINS:
    raise RuntimeError("CIRVALT site, host, or origin configuration is incomplete")

SESSION_COOKIE = "cirvalt_session"
CSRF_COOKIE = "cirvalt_csrf"
SESSION_SECONDS = 12 * 60 * 60
NOTICE_VERSION = "P01-LOCAL-1"
password_hasher = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2,
                                 hash_len=32, salt_len=16, type=Type.ID)
db_pool = ConnectionPool(
    conninfo=DATABASE_URL, min_size=2, max_size=12, max_waiting=96,
    timeout=5, open=False, kwargs={"row_factory": dict_row},
)
dummy_password_hash = password_hasher.hash(secrets.token_urlsafe(24))
attempts = defaultdict(deque)
attempts_lock = threading.Lock()

@asynccontextmanager
async def lifespan(_app):
    db_pool.open(wait=True, timeout=10)
    try:
        yield
    finally:
        db_pool.close()


app = FastAPI(title="CIRVALT ONE P01 Platform", docs_url=None,
              redoc_url=None, openapi_url=None, lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=TRUSTED_HOSTS)


@app.exception_handler(PoolTimeout)
def database_busy(_request: Request, _exc: PoolTimeout):
    return Response(status_code=503, headers={"Retry-After": "1"})


@contextmanager
# CIRVALT-MODULE: CV-P01-PASS-PERSISTENCE-85dd6dff-5fed-407f-9e6c-2a89357e9a56 | pass persistence
def db_connection():
    with db_pool.connection() as conn:
        yield conn


def require_origin(request: Request):
    origin = request.headers.get("origin", "").rstrip("/")
    if origin in PUBLIC_ORIGINS:
        return
    if ALLOW_LAN_ORIGINS:
        parsed = urlsplit(origin)
        host = request.url.hostname or ""
        try:
            private_host = ipaddress.ip_address(host).is_private
        except ValueError:
            private_host = host in ("localhost",) or host.endswith(".local")
        if (parsed.scheme == request.url.scheme and parsed.netloc == request.url.netloc
                and private_host):
            return
    raise HTTPException(403, "origin_not_allowed")


def check_rate_limit(request: Request):
    ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    with attempts_lock:
        bucket = attempts[ip]
        while bucket and now - bucket[0] > 900:
            bucket.popleft()
        if len(bucket) >= 10:
            raise HTTPException(429, "try_later")
        bucket.append(now)


# CIRVALT-MODULE: CV-P01-PASS-SESSION-SECURITY-48eb423c-0aba-4e60-8973-35b69d95c292 | pass session security
def csrf_digest(value: str) -> bytes:
    return hmac.new(CSRF_PEPPER, value.encode("utf-8"), hashlib.sha256).digest()


def require_csrf(request: Request, session=None):
    require_origin(request)
    cookie = request.cookies.get(CSRF_COOKIE, "")
    header = request.headers.get("x-csrf-token", "")
    if not cookie or not header or not hmac.compare_digest(cookie, header):
        raise HTTPException(403, "csrf_invalid")
    if session and not hmac.compare_digest(csrf_digest(cookie), bytes(session["csrf_hash"])):
        raise HTTPException(403, "csrf_invalid")


def encrypt_login_key(email: str) -> bytes:
    nonce = secrets.token_bytes(12)
    return nonce + AESGCM(EMAIL_ENCRYPTION_KEY).encrypt(
        nonce, email.encode("utf-8"), b"cirvalt-p01:login-email:v1")


def email_fingerprint(email: str) -> bytes:
    return hmac.new(EMAIL_FINGERPRINT_KEY, email.encode("utf-8"), hashlib.sha256).digest()


def user_public(row):
    return {
        "id": str(row["id"]),
        "public_id": str(row["public_id"]),
        "display_name": row["display_name"],
        "ranking_opt_in": row["ranking_opt_in"],
    }


def create_login_session(conn, response: Response, user_id):
    raw_session = secrets.token_urlsafe(32)
    raw_csrf = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    conn.execute(
        "INSERT INTO account_sessions(user_id,token_hash,csrf_hash,expires_at) "
        "VALUES(%s,%s,%s,%s)",
        (user_id, hashlib.sha256(raw_session.encode()).digest(), csrf_digest(raw_csrf),
         now + timedelta(seconds=SESSION_SECONDS)),
    )
    response.set_cookie(SESSION_COOKIE, raw_session, max_age=SESSION_SECONDS,
                        httponly=True, secure=COOKIE_SECURE, samesite="strict", path="/")
    response.set_cookie(CSRF_COOKIE, raw_csrf, max_age=SESSION_SECONDS,
                        httponly=False, secure=COOKIE_SECURE, samesite="strict", path="/")


def current_account(request: Request):
    raw = request.cookies.get(SESSION_COOKIE, "")
    if not raw:
        raise HTTPException(401, "authentication_required")
    token_hash = hashlib.sha256(raw.encode()).digest()
    with db_connection() as conn:
        row = conn.execute(
            "SELECT s.id AS session_id,s.csrf_hash,u.id,u.status,p.public_id,"
            "p.display_name,p.ranking_opt_in FROM account_sessions s "
            "JOIN users u ON u.id=s.user_id JOIN profiles p ON p.user_id=u.id "
            "WHERE s.token_hash=%s AND s.revoked_at IS NULL AND s.expires_at>now()",
            (token_hash,),
        ).fetchone()
    if not row or row["status"] != "active":
        raise HTTPException(401, "authentication_required")
    return row


def current_admin(request: Request):
    """Require an active account session explicitly granted the admin role."""
    raw = request.cookies.get(SESSION_COOKIE, "")
    if not raw:
        raise HTTPException(401, "admin_authentication_required")
    token_hash = hashlib.sha256(raw.encode()).digest()
    with db_connection() as conn:
        row = conn.execute(
            "SELECT s.id AS session_id,s.csrf_hash,u.id,u.status "
            "FROM account_sessions s JOIN users u ON u.id=s.user_id "
            "JOIN user_roles r ON r.user_id=u.id AND r.role='admin' "
            "WHERE s.token_hash=%s AND s.revoked_at IS NULL AND s.expires_at>now()",
            (token_hash,),
        ).fetchone()
    if not row or row["status"] != "active":
        raise HTTPException(401, "admin_authentication_required")
    return row


# CIRVALT-MODULE: CV-P01-PASS-BOUNDARY-SCHEMAS-1d099c4a-4b65-4579-a07e-0cc49be84fbd | pass boundary schemas
class AccountInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    display_name: str = Field(min_length=1, max_length=50)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    ranking_opt_in: bool = False
    privacy_acknowledged: bool


class LoginInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class AdminBootstrapInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    display_name: str = Field(min_length=1, max_length=50)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    privacy_acknowledged: bool


class ProfilePatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    display_name: Optional[str] = Field(default=None, min_length=1, max_length=50)
    ranking_opt_in: Optional[bool] = None


class ClaimInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=6, max_length=7)
    request_id: uuid.UUID


@app.middleware("http")
async def request_size_limit(request: Request, call_next):
    try:
        content_length = int(request.headers.get("content-length", "0"))
    except ValueError:
        return Response(status_code=400)
    if content_length > 32768:
        return Response(status_code=413)
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Cache-Control", "no-store")
    return response


@app.get("/v1/csrf")
# CIRVALT-MODULE: CV-P01-PASS-CSRF-BOOTSTRAP-884fdc93-a49e-4498-8121-a5947527303e | pass csrf bootstrap
def csrf_bootstrap(request: Request, response: Response):
    token = request.cookies.get(CSRF_COOKIE, "")
    raw_session = request.cookies.get(SESSION_COOKIE, "")
    if raw_session:
        digest = hashlib.sha256(raw_session.encode()).digest()
        with db_connection() as conn:
            session = conn.execute(
                "SELECT csrf_hash FROM account_sessions WHERE token_hash=%s "
                "AND revoked_at IS NULL AND expires_at>now()", (digest,),
            ).fetchone()
            if session and token and hmac.compare_digest(
                    csrf_digest(token), bytes(session["csrf_hash"])):
                return {"csrf_token": token}
            token = secrets.token_urlsafe(32)
            if session:
                conn.execute("UPDATE account_sessions SET csrf_hash=%s WHERE token_hash=%s",
                             (csrf_digest(token), digest))
    if not token:
        token = secrets.token_urlsafe(32)
    response.set_cookie(CSRF_COOKIE, token, max_age=SESSION_SECONDS,
                        httponly=False, secure=COOKIE_SECURE, samesite="strict", path="/")
    return {"csrf_token": token}


@app.get("/healthz")
def healthz():
    try:
        with db_connection() as conn:
            conn.execute("SELECT 1")
        return {"status": "ok", "service": "cirvalt-p01-platform"}
    except Exception:
        raise HTTPException(503, "database_unavailable")


@app.post("/v1/accounts", status_code=201)
# CIRVALT-MODULE: CV-P01-PASS-ACCOUNT-LIFECYCLE-ae94ba1e-7cb1-48c2-a37b-0639f2349436 | pass account lifecycle
def create_account(payload: AccountInput, request: Request, response: Response):
    require_csrf(request)
    check_rate_limit(request)
    if not payload.privacy_acknowledged:
        raise HTTPException(422, "privacy_notice_required")
    email = str(payload.email).strip().casefold()
    display_name = payload.display_name.strip()
    if not display_name:
        raise HTTPException(422, "display_name_required")
    try:
        with db_connection() as conn:
            with conn.transaction():
                user = conn.execute(
                    "INSERT INTO users(login_key_ciphertext,login_key_fingerprint,password_hash) "
                    "VALUES(%s,%s,%s) RETURNING id",
                    (encrypt_login_key(email), email_fingerprint(email),
                     password_hasher.hash(payload.password)),
                ).fetchone()
                conn.execute("INSERT INTO user_roles(user_id,role) VALUES(%s,'participant')",
                             (user["id"],))
                profile = conn.execute(
                    "INSERT INTO profiles(user_id,display_name,ranking_opt_in) "
                    "VALUES(%s,%s,%s) RETURNING public_id,display_name,ranking_opt_in",
                    (user["id"], display_name, payload.ranking_opt_in),
                ).fetchone()
                conn.execute(
                    "INSERT INTO privacy_records(user_id,purpose,notice_version,choice) "
                    "VALUES(%s,'account',%s,'acknowledged')",
                    (user["id"], NOTICE_VERSION),
                )
                if payload.ranking_opt_in:
                    conn.execute(
                        "INSERT INTO privacy_records(user_id,purpose,notice_version,choice) "
                        "VALUES(%s,'public_ranking',%s,'granted')",
                        (user["id"], NOTICE_VERSION),
                    )
                create_login_session(conn, response, user["id"])
        profile["id"] = user["id"]
        return {"account": user_public(profile)}
    except UniqueViolation:
        raise HTTPException(409, "account_unavailable")


@app.post("/v1/login")
# CIRVALT-MODULE: CV-P01-PASS-AUTHENTICATION-a32e4b95-e77d-478e-9bc7-67a429922d75 | pass authentication
def login(payload: LoginInput, request: Request, response: Response):
    require_csrf(request)
    check_rate_limit(request)
    email = str(payload.email).strip().casefold()
    with db_connection() as conn:
        row = conn.execute(
            "SELECT u.id,u.password_hash,u.status,p.public_id,p.display_name,p.ranking_opt_in "
            "FROM users u JOIN profiles p ON p.user_id=u.id "
            "WHERE u.login_key_fingerprint=%s",
            (email_fingerprint(email),),
        ).fetchone()
        encoded_hash = row["password_hash"] if row else dummy_password_hash
        try:
            valid_password = password_hasher.verify(encoded_hash, payload.password)
        except (argon_errors.VerificationError, argon_errors.InvalidHashError):
            valid_password = False
        if not row or row["status"] != "active" or not valid_password:
            raise HTTPException(401, "credentials_invalid")
        create_login_session(conn, response, row["id"])
    return {"account": user_public(row)}


@app.post("/v1/admin/login")
# CIRVALT-MODULE: CV-P01-PASS-ADMIN-AUTH-dad69f5f-90dc-427d-9bf7-e9195eff19f0 | pass admin auth
def admin_login(payload: LoginInput, request: Request, response: Response):
    """Authenticate only existing accounts with an explicitly granted admin role."""
    require_csrf(request)
    check_rate_limit(request)
    email = str(payload.email).strip().casefold()
    with db_connection() as conn:
        row = conn.execute(
            "SELECT u.id,u.password_hash,u.status FROM users u "
            "JOIN user_roles r ON r.user_id=u.id AND r.role='admin' "
            "WHERE u.login_key_fingerprint=%s",
            (email_fingerprint(email),),
        ).fetchone()
        encoded_hash = row["password_hash"] if row else dummy_password_hash
        try:
            valid_password = password_hasher.verify(encoded_hash, payload.password)
        except (argon_errors.VerificationError, argon_errors.InvalidHashError):
            valid_password = False
        if not row or row["status"] != "active" or not valid_password:
            raise HTTPException(401, "admin_credentials_invalid")
        create_login_session(conn, response, row["id"])
    return {"authenticated": True}


@app.get("/v1/admin/bootstrap-status")
def admin_bootstrap_status():
    with db_connection() as conn:
        exists = conn.execute(
            "SELECT EXISTS(SELECT 1 FROM user_roles WHERE role='admin') AS has_admin"
        ).fetchone()["has_admin"]
    return {"available": not exists}


@app.post("/v1/admin/bootstrap", status_code=201)
def admin_bootstrap(payload: AdminBootstrapInput, request: Request,
                    response: Response):
    """Create the first operator only from the machine hosting the local API."""
    require_csrf(request)
    check_rate_limit(request)
    client_host = request.client.host if request.client else ""
    try:
        local_request = ipaddress.ip_address(client_host).is_loopback
    except ValueError:
        local_request = False
    if not local_request:
        raise HTTPException(403, "admin_setup_localhost_only")
    if not payload.privacy_acknowledged:
        raise HTTPException(422, "privacy_notice_required")
    email = str(payload.email).strip().casefold()
    display_name = payload.display_name.strip()
    if not display_name:
        raise HTTPException(422, "display_name_required")
    try:
        with db_connection() as conn:
            with conn.transaction():
                conn.execute("SELECT pg_advisory_xact_lock(hashtext('cirvalt-admin-bootstrap')::bigint)")
                exists = conn.execute(
                    "SELECT EXISTS(SELECT 1 FROM user_roles WHERE role='admin') AS has_admin"
                ).fetchone()["has_admin"]
                if exists:
                    raise HTTPException(409, "admin_setup_closed")
                user = conn.execute(
                    "INSERT INTO users(login_key_ciphertext,login_key_fingerprint,password_hash) "
                    "VALUES(%s,%s,%s) RETURNING id",
                    (encrypt_login_key(email), email_fingerprint(email),
                     password_hasher.hash(payload.password)),
                ).fetchone()
                conn.execute("INSERT INTO user_roles(user_id,role) VALUES(%s,'admin')",
                             (user["id"],))
                conn.execute(
                    "INSERT INTO profiles(user_id,display_name,ranking_opt_in) "
                    "VALUES(%s,%s,false)", (user["id"], display_name),
                )
                conn.execute(
                    "INSERT INTO privacy_records(user_id,purpose,notice_version,choice) "
                    "VALUES(%s,'account',%s,'acknowledged')",
                    (user["id"], NOTICE_VERSION),
                )
                create_login_session(conn, response, user["id"])
    except UniqueViolation:
        raise HTTPException(409, "account_unavailable")
    return {"authenticated": True}


@app.get("/v1/admin/session")
def admin_session(_admin=Depends(current_admin)):
    return {"authenticated": True}


@app.post("/v1/admin/logout", status_code=204)
def admin_logout(request: Request, response: Response,
                 admin=Depends(current_admin)):
    require_csrf(request, admin)
    with db_connection() as conn:
        conn.execute("UPDATE account_sessions SET revoked_at=now() WHERE id=%s",
                     (admin["session_id"],))
    response.delete_cookie(SESSION_COOKIE, path="/", secure=COOKIE_SECURE,
                           httponly=True, samesite="strict")
    response.delete_cookie(CSRF_COOKIE, path="/", secure=COOKIE_SECURE,
                           httponly=False, samesite="strict")
    response.status_code = 204
    return response


@app.get("/v1/me")
# CIRVALT-MODULE: CV-P01-PASS-PROFILE-READ-2918c1ca-5fb5-48c6-9873-f79a00bc905b | pass profile read
def me(account=Depends(current_account)):
    return {"account": user_public(account)}


@app.patch("/v1/me")
# CIRVALT-MODULE: CV-P01-PASS-PROFILE-WRITE-29828eab-d18b-4eea-a727-ad8b2680d20a | pass profile write
def update_profile(payload: ProfilePatch, request: Request,
                   account=Depends(current_account)):
    require_csrf(request, account)
    if payload.display_name is None and payload.ranking_opt_in is None:
        raise HTTPException(422, "no_profile_changes")
    with db_connection() as conn:
        with conn.transaction():
            row = conn.execute(
                "UPDATE profiles SET display_name=COALESCE(%s,display_name), "
                "ranking_opt_in=COALESCE(%s,ranking_opt_in),updated_at=now() "
                "WHERE user_id=%s RETURNING public_id,display_name,ranking_opt_in",
                (payload.display_name.strip() if payload.display_name is not None else None,
                 payload.ranking_opt_in, account["id"]),
            ).fetchone()
            if payload.ranking_opt_in is not None:
                conn.execute(
                    "INSERT INTO privacy_records(user_id,purpose,notice_version,choice) "
                    "VALUES(%s,'public_ranking',%s,%s)",
                    (account["id"], NOTICE_VERSION,
                     "granted" if payload.ranking_opt_in else "withdrawn"),
                )
    row["id"] = account["id"]
    return {"account": user_public(row)}


@app.post("/v1/logout", status_code=204)
def logout(request: Request, response: Response,
           account=Depends(current_account)):
    require_csrf(request, account)
    with db_connection() as conn:
        conn.execute("UPDATE account_sessions SET revoked_at=now() WHERE id=%s",
                     (account["session_id"],))
    response.delete_cookie(SESSION_COOKIE, path="/", secure=COOKIE_SECURE,
                           httponly=True, samesite="strict")
    response.delete_cookie(CSRF_COOKIE, path="/", secure=COOKIE_SECURE,
                           httponly=False, samesite="strict")
    response.status_code = 204
    return response


@app.get("/v1/ranking")
# CIRVALT-MODULE: CV-P01-PASS-RANKING-READ-94d5a791-0c81-4ee7-8ba7-1d165597319d | pass ranking read
def ranking():
    with db_connection() as conn:
        rows = conn.execute(
            "SELECT public_id,display_name,avatar_object_key,points FROM public_ranking "
            "ORDER BY points DESC,display_name ASC LIMIT 100"
        ).fetchall()
    entries = [{"public_id": str(row["public_id"]),
                "display_name": row["display_name"],
                "avatar": row["avatar_object_key"], "points": row["points"]}
               for row in rows]
    return {"available": True, "entries": entries, "count": len(entries)}


@app.get("/v1/profiles/{public_id}")
def public_profile(public_id: uuid.UUID):
    with db_connection() as conn:
        row = conn.execute(
            "SELECT p.public_id,p.display_name,p.avatar_object_key, "
            "COALESCE(sum(l.points),0)::bigint AS points,count(l.id)::bigint AS contributions "
            "FROM profiles p JOIN users u ON u.id=p.user_id AND u.status='active' "
            "LEFT JOIN score_ledger l ON l.user_id=p.user_id "
            "WHERE p.public_id=%s AND p.ranking_opt_in=true "
            "GROUP BY p.public_id,p.display_name,p.avatar_object_key",
            (public_id,),
        ).fetchone()
    if not row:
        raise HTTPException(404, "profile_not_found")
    return {"public_id": str(row["public_id"]), "display_name": row["display_name"],
            "avatar": row["avatar_object_key"], "points": row["points"],
            "contributions": row["contributions"]}


# CIRVALT-MODULE: CV-P01-PASS-CORE-DISCOVERY-ADAPTER-64124985-0f54-4124-b36a-66d3eb85fef2 | pass core discovery adapter
def discover_core_url():
    """Resolve the advertised station service each time so DHCP changes are followed."""
    if CORE_URL:
        return CORE_URL
    try:
        result = subprocess.run(
            ["avahi-browse", "-rt", "_cirvalt-core._tcp"], check=True,
            capture_output=True, text=True, timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        raise HTTPException(503, "station_unavailable")
    blocks = re.split(r"(?m)^= ", result.stdout)
    blocks.sort(key=lambda block: 0 if "IPv4" in block else 1)
    for block in blocks:
        if "station=one-p01" not in block:
            continue
        address = re.search(r"address = \[([^]]+)\]", block)
        port = re.search(r"port = \[(\d+)\]", block)
        if address and port:
            host = address.group(1)
            if ":" in host:
                host = "[{}]".format(host)
            return "http://{}:{}".format(host, port.group(1))
    raise HTTPException(503, "station_unavailable")


def core_request(path, method="GET", payload=None, admin=True):
    """Proxy authenticated station administration without exposing CORE tokens to browsers."""
    token = CORE_ADMIN_TOKEN if admin else CORE_DEVICE_TOKEN
    if not token:
        raise HTTPException(503, "station_admin_not_configured")
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        discover_core_url() + path, data=body, method=method,
        headers={"Authorization": "Bearer " + token,
                 "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=8) as result:
            return json.loads(result.read(65537).decode("utf-8"))
    except urllib.error.HTTPError as error:
        try:
            detail = json.loads(error.read(8192).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            detail = {}
        raise HTTPException(error.code if error.code < 500 else 503,
                            detail.get("error", "station_request_failed"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        raise HTTPException(503, "station_unavailable")


@app.get("/v1/admin/station")
# CIRVALT-MODULE: CV-P01-PASS-ADMIN-STATION-READ-9a45ad10-a96d-4f2c-af27-0018220c8294 | pass admin station read
def admin_station(_admin=Depends(current_admin)):
    try:
        result = core_request("/v1/admin/status")
        return {"available": True, **result}
    except HTTPException as error:
        return {"available": False, "status": "unavailable",
                "reason": error.detail, "station_id": "one-p01"}


@app.get("/v1/admin/mqtt")
def admin_mqtt(_admin=Depends(current_admin)):
    return core_request("/v1/admin/mqtt")


@app.put("/v1/admin/mqtt")
def admin_mqtt_save(payload: dict, request: Request,
                    admin=Depends(current_admin)):
    require_csrf(request, admin)
    return core_request("/v1/admin/mqtt", "PUT", payload)


@app.post("/v1/admin/mqtt/test")
def admin_mqtt_test(request: Request, admin=Depends(current_admin)):
    require_csrf(request, admin)
    return core_request("/v1/admin/mqtt/test", "POST", {})


@app.post("/v1/admin/components/test")
def admin_component_test(payload: dict, request: Request,
                         admin=Depends(current_admin)):
    require_csrf(request, admin)
    return core_request("/v1/admin/components/test", "POST", payload)


@app.post("/v1/admin/led")
def admin_led_command(payload: dict, request: Request,
                      admin=Depends(current_admin)):
    require_csrf(request, admin)
    return core_request("/v1/admin/led", "POST", payload)


@app.post("/v1/admin/servo")
def admin_servo_test(payload: dict, request: Request,
                     admin=Depends(current_admin)):
    require_csrf(request, admin)
    return core_request("/v1/admin/servo", "POST", payload)


@app.post("/v1/participation/claim")
# CIRVALT-MODULE: CV-P01-PASS-CODE-CLAIM-569140e2-98a5-4515-8a23-467f6bc9e9de | pass code claim
def claim_station_code(payload: ClaimInput, request: Request,
                       account=Depends(current_account)):
    require_csrf(request, account)
    raw_code = re.sub(r"[-\s]", "", payload.code)
    if not re.fullmatch(r"[0-9]{6}", raw_code):
        raise HTTPException(422, "code_format_invalid")
    station_id = "one-p01"
    user_ref = str(account["id"])
    issued_at = str(int(time.time()))
    code_hash = hashlib.sha256(raw_code.encode("ascii")).hexdigest()
    canonical = "\n".join(("v1", station_id, user_ref, str(payload.request_id),
                            code_hash, issued_at))
    signature = hmac.new(CORE_CLAIM_KEY, canonical.encode("utf-8"), hashlib.sha256).hexdigest()
    body = json.dumps({
        "code": raw_code, "request_id": str(payload.request_id),
        "station_id": station_id, "user_ref": user_ref,
        "platform_issued_at": issued_at, "platform_signature": signature,
    }).encode("utf-8")
    url = discover_core_url() + "/v1/sessions/claim"
    req = urllib.request.Request(url, data=body,
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as result:
            data = json.loads(result.read(32769).decode("utf-8"))
            return {"session": data["session"]}
    except urllib.error.HTTPError as error:
        try:
            data = json.loads(error.read(8192).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            data = {}
        mapped = {
            "code_unavailable": (404, "code_unavailable"),
            "station_has_active_session": (409, "station_has_active_session"),
            "station_occupied": (409, "station_has_active_session"),
        }
        status, message = mapped.get(data.get("error"), (503, "station_unavailable"))
        raise HTTPException(status, message)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError):
        raise HTTPException(503, "station_unavailable")


app.mount("/", StaticFiles(directory=str(SITE_DIR), html=True), name="site")
