"""Password value object — wraps a bcrypt/argon2 hash string."""
from dataclasses import dataclass


@dataclass(frozen=True)
class HashedPassword:
    """Holds an already-hashed password. Never stores plaintext."""
    value: str

    def __repr__(self) -> str:
        return "HashedPassword(***)"

    def __str__(self) -> str:
        return self.value
