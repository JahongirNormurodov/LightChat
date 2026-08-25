from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class RefreshTokenEntity:
    id: int
    user_id: int
    token_hash: str
    expires_at: datetime
    created_at: datetime = field(default_factory=datetime.utcnow)

    def is_expired(self) -> bool:
        return datetime.utcnow() > self.expires_at
