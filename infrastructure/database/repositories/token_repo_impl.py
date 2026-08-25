"""TokenRepositoryImpl — SQLAlchemy async implementation."""
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.token import RefreshTokenEntity
from app.interfaces.repositories.token_repo import ITokenRepository
from infrastructure.database.models.token_model import RefreshTokenModel


def _to_entity(row: RefreshTokenModel) -> RefreshTokenEntity:
    return RefreshTokenEntity(
        id=row.id,
        user_id=row.user_id,
        token_hash=row.token_hash,
        expires_at=row.expires_at,
        created_at=row.created_at,
    )


class TokenRepositoryImpl(ITokenRepository):

    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(
        self,
        user_id: int,
        token_hash: str,
        expires_at: datetime,
    ) -> RefreshTokenEntity:
        row = RefreshTokenModel(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self._db.add(row)
        await self._db.commit()
        await self._db.refresh(row)
        return _to_entity(row)

    async def get_by_hash(self, token_hash: str) -> Optional[RefreshTokenEntity]:
        result = await self._db.execute(
            select(RefreshTokenModel).where(
                RefreshTokenModel.token_hash == token_hash
            )
        )
        row = result.scalar_one_or_none()
        return _to_entity(row) if row else None

    async def revoke(self, token_hash: str) -> None:
        result = await self._db.execute(
            select(RefreshTokenModel).where(
                RefreshTokenModel.token_hash == token_hash
            )
        )
        row = result.scalar_one_or_none()
        if row:
            await self._db.delete(row)
            await self._db.commit()

    async def revoke_all_for_user(self, user_id: int) -> None:
        result = await self._db.execute(
            select(RefreshTokenModel).where(
                RefreshTokenModel.user_id == user_id
            )
        )
        rows = result.scalars().all()
        for row in rows:
            await self._db.delete(row)
        await self._db.commit()
