"""VerifyEmailUseCase — marks user as verified via emailed token."""
from app.interfaces.repositories.user_repo import IUserRepository
from app.domain.value_objects.exceptions import InvalidTokenError, UserNotFoundError


class VerifyEmailUseCase:

    def __init__(self, user_repo: IUserRepository, cache_service) -> None:
        self._users = user_repo
        self._cache = cache_service

    async def execute(self, token: str) -> None:
        cache_key = f"verify_email:{token}"
        user_id_str = await self._cache.get(cache_key)
        if not user_id_str:
            raise InvalidTokenError("Verification token invalid or expired.")

        user = await self._users.get_by_id(int(user_id_str))
        if not user:
            raise UserNotFoundError(user_id_str)

        user.is_verified = True
        await self._users.update(user)
        await self._cache.delete(cache_key)
