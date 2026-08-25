"""GetProfileUseCase — returns a user's profile."""
from app.domain.entities.user import ProfileEntity
from app.interfaces.repositories.user_repo import IUserRepository
from app.domain.value_objects.exceptions import UserNotFoundError


class GetProfileUseCase:

    def __init__(self, user_repo: IUserRepository) -> None:
        self._users = user_repo

    async def execute(self, user_id: int) -> ProfileEntity:
        profile = await self._users.get_profile(user_id)
        if not profile:
            raise UserNotFoundError(str(user_id))
        return profile
