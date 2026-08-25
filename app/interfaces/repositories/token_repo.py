"""Abstract repository port for RefreshToken."""
from abc import ABC, abstractmethod
from typing import Optional

from app.domain.entities.token import RefreshTokenEntity


class ITokenRepository(ABC):

    @abstractmethod
    async def create(
        self,
        user_id: int,
        token_hash: str,
        expires_at,
    ) -> RefreshTokenEntity: ...

    @abstractmethod
    async def get_by_hash(self, token_hash: str) -> Optional[RefreshTokenEntity]: ...

    @abstractmethod
    async def revoke(self, token_hash: str) -> None: ...

    @abstractmethod
    async def revoke_all_for_user(self, user_id: int) -> None: ...
