# CIRVALT MODULE
# ID: CV-P01-PASS-24743a73-c485-4c58-860a-039d6b5b77f7
# DOMAIN: PASS
# PURPOSE: PASS/modules/platform/configure_local.py
# CIRVALT MODULE: CV-PASS-SECTION-4c7c8c5f-2d9c-4735-a289-e1e41c52a0fc | Responsabilidade: PASS/modules/platform/configure_local.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Create private development credentials once; never print them."""

import base64
import secrets
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
ENV_FILE = REPO / "PASS" / "legacy" / "platform" / ".env.local"


def key():
    return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("ascii")


def main():
    if ENV_FILE.exists():
        print("Private platform configuration already exists; preserved.")
        return
    password = secrets.token_urlsafe(36)
    site = REPO.parent / "Cirvalt" / "IMPACT" / "site"
    if not site.is_dir():
        raise SystemExit("The sibling CIRVALT repository with IMPACT/site/ must be available first.")
    values = {
        "POSTGRES_DB": "cirvalt_p01",
        "POSTGRES_USER": "cirvalt_p01",
        "POSTGRES_PASSWORD": password,
        "CIRVALT_DATABASE_URL": (
            "postgresql://cirvalt_p01:{}@127.0.0.1:55432/cirvalt_p01".format(password)
        ),
        "CIRVALT_SITE_DIR": str(site),
        "CIRVALT_TRUSTED_HOSTS": "localhost,127.0.0.1",
        "CIRVALT_PUBLIC_ORIGINS": "http://localhost:8765,http://127.0.0.1:8765",
        "CIRVALT_COOKIE_SECURE": "0",
        "CIRVALT_CORE_URL": "",
        "CIRVALT_CORE_CLAIM_KEY_B64": key(),
        "CIRVALT_EMAIL_ENCRYPTION_KEY_B64": key(),
        "CIRVALT_EMAIL_FINGERPRINT_KEY_B64": key(),
        "CIRVALT_CSRF_PEPPER_B64": key(),
    }
    ENV_FILE.write_text("".join("{}={}\n".format(k, v) for k, v in values.items()),
                        encoding="utf-8")
    ENV_FILE.chmod(0o600)
    print("Created private PostgreSQL and account keys in PASS/modules/platform/.env.local.")
    print("Install the matching claim key on the station before enabling code claims.")


if __name__ == "__main__":
    main()
