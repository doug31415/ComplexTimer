import hashlib
import secrets

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VeriflyMismatchError

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VeriflyMismatchError, InvalidHashError):
        return False


def generate_token() -> str:
    """A URL-safe random string with 256 bits of entropy."""
    return str(secrets.token_urlsafe(32))


def hash_token(token: str) -> str:
    """Tokens are already high-entropy, so a fast hash is fine (unlike passwords)."""
    return hashlib.sha256(token.encode()).hexdigest()
