"""Password hashing, session tokens and encryption at rest."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import stat
from functools import lru_cache

from cryptography.fernet import Fernet, InvalidToken

from .config import DATA_DIR, IS_PRODUCTION

# scrypt cost settings (OWASP's N=2^15, r=8, p=3 option).
_N, _R, _P = 2**15, 8, 3
_MAXMEM = 128 * 1024 * 1024


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=_N, r=_R, p=_P, maxmem=_MAXMEM, dklen=32)
    b64 = lambda b: base64.b64encode(b).decode()  # noqa: E731
    return f"scrypt${_N}${_R}${_P}${b64(salt)}${b64(digest)}"


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, n, r, p, salt_b64, digest_b64 = stored.split("$")
        if scheme != "scrypt":
            return False
        salt, expected = base64.b64decode(salt_b64), base64.b64decode(digest_b64)
        actual = hashlib.scrypt(
            password.encode(), salt=salt, n=int(n), r=int(r), p=int(p), maxmem=_MAXMEM, dklen=len(expected)
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(actual, expected)


# A real hash to compare against when the email is unknown, so timing does not
# reveal whether an account exists.
DUMMY_HASH = hash_password("not-a-real-password")


def new_session_token() -> str:
    return secrets.token_urlsafe(32)


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


@lru_cache(maxsize=1)
def _fernet() -> Fernet:
    key = os.environ.get("NIROGI_DATA_KEY")
    if key:
        return Fernet(key.encode())
    if IS_PRODUCTION:
        raise RuntimeError("NIROGI_DATA_KEY must be set in production")
    # Development only: create a local key file once and reuse it.
    key_path = DATA_DIR / "dev.key"
    if not key_path.exists():
        key_path.parent.mkdir(parents=True, exist_ok=True)
        key_path.write_bytes(Fernet.generate_key())
        key_path.chmod(stat.S_IRUSR | stat.S_IWUSR)
    return Fernet(key_path.read_bytes())


def encrypt_json(obj: dict) -> bytes:
    return _fernet().encrypt(json.dumps(obj, separators=(",", ":")).encode())


def decrypt_json(blob: bytes) -> dict:
    try:
        return json.loads(_fernet().decrypt(blob))
    except InvalidToken as exc:
        raise ValueError("could not decrypt stored data") from exc
