# /// script
# requires-python = ">=3.11"
# ///
"""Create .env with new secrets. Usage: uv run setup.py"""

import base64
import hashlib
import hmac
import json
import re
import secrets
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEARS = 5


def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def sign(claims: dict, secret: str) -> str:
    """A login token (JWT) that Supabase accepts."""
    body = ".".join(b64(json.dumps(part).encode()) for part in ({"alg": "HS256", "typ": "JWT"}, claims))
    return f"{body}.{b64(hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest())}"


def new_settings() -> str:
    now, jwt_secret = int(time.time()), secrets.token_hex(32)
    long_lived = {"iss": "supabase", "iat": now, "exp": now + YEARS * 365 * 86400}
    values = {
        "DB_PASSWORD": secrets.token_hex(24),
        "JWT_SECRET": jwt_secret,
        "PUBLIC_KEY": sign({"role": "anon", **long_lived}, jwt_secret),
        "SECRET_KEY": sign({"role": "service_role", **long_lived}, jwt_secret),
        "REALTIME_SECRET": secrets.token_hex(32),
        "REALTIME_DB_KEY": secrets.token_hex(8),
        "RESTIC_PASSWORD": secrets.token_hex(24),
    }
    text = (HERE / ".env.example").read_text(encoding="utf-8")
    text = text.replace('# Don\'t fill this in by hand: "uv run setup.py" copies it to .env and creates every secret.\n\n', "")
    return re.sub(r"^(\w+)=$", lambda m: f"{m[1]}={values[m[1]]}", text, flags=re.MULTILINE)


if __name__ == "__main__":
    target = HERE / ".env"
    if target.exists():
        sys.exit(".env already exists. Changing its secrets would lock you out of your data.")
    target.write_text(new_settings(), encoding="utf-8", newline="\n")
    print("Created .env. Save a copy of RESTIC_PASSWORD away from this computer.")
