"""UserRepositoryImpl — SQLAlchemy async implementation."""
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.user import ProfileEntity, UserEntity
from app.interfaces.repositories.user_repo import IUserRepository
from infrastructure.database.models.user_model import ProfileModel, UserModel


def _to_user_entity(row: UserModel) -> UserEntity:
    return UserEntity(
        id=row.id,
        username=row.username,
        email=row.email,
        hashed_password=row.hashed_password,
        is_active=row.is_active,
        is_verified=row.is_verified,
        is_superuser=row.is_superuser,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _to_profile_entity(row: ProfileModel) -> ProfileEntity:
    return ProfileEntity(
        id=row.id,
        user_id=row.user_id,
        first_name=row.first_name,
        last_name=row.last_name,
        avatar_url=row.avatar_url,
        cover_url=row.cover_url,
        bio=row.bio,
        website=row.website,
        location=row.location,
        gender=row.gender,
        birthday=row.birthday,
        is_private=row.is_private,
        updated_at=row.updated_at,
    )


class UserRepositoryImpl(IUserRepository):

    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, user_id: int) -> Optional[UserEntity]:
        result = await self._db.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        row = result.scalar_one_or_none()
        return _to_user_entity(row) if row else None

    async def get_by_email(self, email: str) -> Optional[UserEntity]:
        result = await self._db.execute(
            select(UserModel).where(UserModel.email == email)
        )
        row = result.scalar_one_or_none()
        return _to_user_entity(row) if row else None

    async def get_by_username(self, username: str) -> Optional[UserEntity]:
        result = await self._db.execute(
            select(UserModel).where(UserModel.username == username)
        )
        row = result.scalar_one_or_none()
        return _to_user_entity(row) if row else None

    async def create(
        self,
        username: str,
        email: str,
        hashed_password: str,
    ) -> UserEntity:
        user = UserModel(
            username=username,
            email=email,
            hashed_password=hashed_password,
        )
        self._db.add(user)
        await self._db.flush()

        profile = ProfileModel(user_id=user.id)
        self._db.add(profile)
        await self._db.flush()
        await self._db.commit()
        await self._db.refresh(user)
        return _to_user_entity(user)

    async def update(self, user: UserEntity) -> Optional[UserEntity]:
        result = await self._db.execute(
            select(UserModel).where(UserModel.id == user.id)
        )
        row = result.scalar_one_or_none()
        if not row:
            return None

        row.username = user.username
        row.email = user.email
        row.hashed_password = user.hashed_password
        row.is_active = user.is_active
        row.is_verified = user.is_verified
        row.is_superuser = user.is_superuser

        await self._db.commit()
        await self._db.refresh(row)
        return _to_user_entity(row)

    async def get_profile(self, user_id: int) -> Optional[ProfileEntity]:
        result = await self._db.execute(
            select(ProfileModel).where(ProfileModel.user_id == user_id)
        )
        row = result.scalar_one_or_none()
        return _to_profile_entity(row) if row else None

    async def update_profile(self, profile: ProfileEntity) -> Optional[ProfileEntity]:
        result = await self._db.execute(
            select(ProfileModel).where(ProfileModel.id == profile.id)
        )
        row = result.scalar_one_or_none()
        if not row:
            return None

        row.first_name = profile.first_name
        row.last_name = profile.last_name
        row.avatar_url = profile.avatar_url
        row.cover_url = profile.cover_url
        row.bio = profile.bio
        row.website = profile.website
        row.location = profile.location
        row.gender = profile.gender
        row.birthday = profile.birthday
        row.is_private = profile.is_private

        await self._db.commit()
        await self._db.refresh(row)
        return _to_profile_entity(row)