"""Abstract repository port for User."""
from abc import ABC, abstractmethod
from typing import Optional

from app.domain.entities.user import UserEntity, ProfileEntity


class IUserRepository(ABC):

    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[UserEntity]: ...

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[UserEntity]: ...

    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[UserEntity]: ...

    @abstractmethod
    async def create(
        self,
        username: str,
        email: str,
        hashed_password: str,
    ) -> UserEntity: ...

    @abstractmethod
    async def update(self, user: UserEntity) -> UserEntity: ...

    @abstractmethod
    async def get_profile(self, user_id: int) -> Optional[ProfileEntity]: ...

    @abstractmethod
    async def update_profile(self, profile: ProfileEntity) -> ProfileEntity: ...
