# CIRVALT MODULE
# ID: CV-P01-PASS-573cf653-1853-4f58-aa91-adc6ab4e09b4
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/k6/seed.py
# CIRVALT MODULE: CV-PASS-SECTION-051d9af0-360a-44c8-9df5-a373d9c0d78e | Responsabilidade: PASS/modules/platform/k6/seed.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Create an isolated, synthetic-only ranking fixture for local k6 runs."""
import base64
import hashlib
import hmac
import os
import secrets
import sys
import uuid

import psycopg
from argon2 import PasswordHasher
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from psycopg.conninfo import conninfo_to_dict
from psycopg.types.json import Jsonb


COUNT = int(os.environ.get("K6_SEED_COUNT", "1000"))
DB_URL = os.environ["CIRVALT_DATABASE_URL"]
if conninfo_to_dict(DB_URL).get("dbname") != "cirvalt_p01_k6":
    raise SystemExit("Refusing to seed: database name must be cirvalt_p01_k6")
if not 1 <= COUNT <= 5000:
    raise SystemExit("K6_SEED_COUNT must be between 1 and 5000")


def key(name):
    return base64.urlsafe_b64decode(os.environ[name])


encryption_key = key("CIRVALT_EMAIL_ENCRYPTION_KEY_B64")
fingerprint_key = key("CIRVALT_EMAIL_FINGERPRINT_KEY_B64")
password_hash = PasswordHasher(time_cost=1, memory_cost=19456, parallelism=1).hash(
    secrets.token_urlsafe(24)
)

with psycopg.connect(DB_URL) as conn:
    existing = conn.execute("SELECT count(*) FROM users").fetchone()[0]
    if existing:
        raise SystemExit(f"Refusing to seed non-empty fixture database ({existing} users)")
    conn.execute(
        "INSERT INTO stations(id,display_name,enabled) VALUES('K6-SYNTHETIC','K6 synthetic fixture',false)"
    )
    policy_id = conn.execute(
        "INSERT INTO score_policies(version,material_points_per_kg,status) "
        "VALUES('K6-SYNTHETIC-ONLY','{}'::jsonb,'draft') RETURNING id"
    ).fetchone()[0]
    for start in range(0, COUNT, 250):
        for number in range(start + 1, min(start + 251, COUNT + 1)):
            email = f"k6-{number:06d}@example.invalid"
            nonce = secrets.token_bytes(12)
            ciphertext = nonce + AESGCM(encryption_key).encrypt(
                nonce, email.encode(), b"cirvalt-p01:login-email:v1"
            )
            fingerprint = hmac.new(fingerprint_key, email.encode(), hashlib.sha256).digest()
            user_id, public_id = uuid.uuid4(), uuid.uuid4()
            conn.execute(
                "INSERT INTO users(id,login_key_ciphertext,login_key_fingerprint,password_hash) "
                "VALUES(%s,%s,%s,%s)", (user_id, ciphertext, fingerprint, password_hash)
            )
            conn.execute(
                "INSERT INTO profiles(user_id,public_id,display_name,ranking_opt_in) "
                "VALUES(%s,%s,%s,true)",
                (user_id, public_id, f"K6 SINTÉTICO {number:04d}"),
            )
            conn.execute("INSERT INTO user_roles(user_id,role) VALUES(%s,'participant')", (user_id,))
            conn.execute(
                "INSERT INTO privacy_records(user_id,purpose,notice_version,choice,metadata) "
                "VALUES(%s,'account','K6-SYNTHETIC','acknowledged',%s),"
                "(%s,'public_ranking','K6-SYNTHETIC','granted',%s)",
                (user_id, Jsonb({"synthetic_k6": True}), user_id,
                 Jsonb({"synthetic_k6": True})),
            )
            code_id = uuid.uuid4()
            conn.execute(
                "INSERT INTO access_codes(id,station_id,code_hash,expires_at,consumed_at,consumed_by) "
                "VALUES(%s,'K6-SYNTHETIC',%s,now(),now(),%s)",
                (code_id, hashlib.sha256(code_id.bytes).digest(), user_id),
            )
            session_id = uuid.uuid4()
            conn.execute(
                "INSERT INTO sessions(id,station_id,user_id,access_code_id,state,ended_at) "
                "VALUES(%s,'K6-SYNTHETIC',%s,%s,'complete',now())",
                (session_id, user_id, code_id),
            )
            event_id = uuid.uuid4()
            conn.execute(
                "INSERT INTO physical_events(event_id,session_id,station_id,event_type,payload,source_sequence,occurred_at) "
                "VALUES(%s,%s,'K6-SYNTHETIC','deposit_confirmed',%s,%s,now())",
                (event_id, session_id, Jsonb({"synthetic_k6": True}), number),
            )
            conn.execute(
                "INSERT INTO score_ledger(user_id,event_id,policy_id,material,weight_g,points) "
                "VALUES(%s,%s,%s,'synthetic_fixture',%s,%s)",
                (user_id, event_id, policy_id, 100 + number % 900, (COUNT - number + 1) * 10),
            )
    print(f"Seeded {COUNT} synthetic K6 participants; no real station events were used.")
