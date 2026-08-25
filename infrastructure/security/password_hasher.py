"""PasswordHasher — Argon2 hashing via pwdlib + token utilities."""
import hashlib
import secrets

from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher


class PasswordHasher:

    def __init__(self) -> None:
        self._ph = PasswordHash([Argon2Hasher()])

    def hash(self, plaintext: str) -> str:
        """Return an Argon2 hash of the plaintext password."""
        return self._ph.hash(plaintext)

    def verify(self, plaintext: str, hashed: str) -> bool:
        """Return True if plaintext matches the stored hash."""
        try:
            return self._ph.verify(plaintext, hashed)
        except Exception:
            return False

    # ── Token helpers (for email verify / password reset) ─────────────────

    @staticmethod
    def generate_token(nbytes: int = 32) -> str:
        """Generate a cryptographically secure URL-safe token."""
        return secrets.token_urlsafe(nbytes)

    @staticmethod
    def hash_token(raw_token: str) -> str:
        """SHA-256 hash of a raw token — safe to store in DB."""
        return hashlib.sha256(raw_token.encode()).hexdigest()
