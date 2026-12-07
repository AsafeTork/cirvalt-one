# CIRVALT MODULE
# ID: CV-P01-PASS-eac6d223-c8bc-47fc-9d8f-6ca6b4ea393e
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/grant_admin.py
# CIRVALT MODULE: CV-PASS-SECTION-0d5f06c6-14b8-4870-89dc-b27625370d6c | Responsabilidade: PASS/modules/platform/grant_admin.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Grant the admin role to an existing local account by its login e-mail."""

import base64
import hashlib
import hmac
import os
import sys

import psycopg


def main():
    if len(sys.argv) != 2 or "@" not in sys.argv[1]:
        raise SystemExit("Usage: python grant_admin.py <account-email>")
    secret = os.environ.get("CIRVALT_EMAIL_FINGERPRINT_KEY_B64", "")
    dsn = os.environ.get("CIRVALT_DATABASE_URL", "")
    if not secret or not dsn:
        raise SystemExit("Load the local platform environment before running this command.")
    key = base64.urlsafe_b64decode(secret)
    if len(key) < 32:
        raise SystemExit("The local account fingerprint key is invalid.")
    email = sys.argv[1].strip().casefold()
    fingerprint = hmac.new(key, email.encode("utf-8"), hashlib.sha256).digest()
    with psycopg.connect(dsn) as conn:
        user = conn.execute(
            "SELECT id FROM users WHERE login_key_fingerprint=%s AND status='active'",
            (fingerprint,),
        ).fetchone()
        if not user:
            raise SystemExit("No active account matches that e-mail.")
        conn.execute(
            "INSERT INTO user_roles(user_id,role) VALUES(%s,'admin') "
            "ON CONFLICT(user_id,role) DO NOTHING", (user[0],),
        )
    print("Admin role granted to the existing account.")


if __name__ == "__main__":
    main()
