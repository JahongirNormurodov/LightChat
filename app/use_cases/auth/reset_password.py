"""ResetPasswordUseCase — two-step: request reset + confirm new password."""
from app.interfaces.repositories.user_repo import IUserRepository
from app.interfaces.services.email_service import IEmailService
from app.domain.value_objects.exceptions import InvalidTokenError, UserNotFoundError


class ResetPasswordUseCase:

    def __init__(
        self,
        user_repo: IUserRepository,
        email_service: IEmailService,
        cache_service,
        password_hasher,
    ) -> None:
        self._users = user_repo
        self._email = email_service
        self._cache = cache_service
        self._hasher = password_hasher

    # ── Step 1: send reset link ───────────────────────────────────────────
    async def request_reset(self, email: str) -> None:
        user = await self._users.get_by_email(email)
        if not user:
            # Don't reveal if email exists; silently return
            return

        token = self._hasher.generate_token()
        await self._cache.set(f"reset_password:{token}", str(user.id), ttl_seconds=1800)
        await self._email.send_password_reset_email(email, token)

    # ── Step 2: apply new password ────────────────────────────────────────
    async def confirm_reset(self, token: str, new_password: str) -> None:
        cache_key = f"reset_password:{token}"
        user_id_str = await self._cache.get(cache_key)
        if not user_id_str:
            raise InvalidTokenError("Reset token invalid or expired.")

        user = await self._users.get_by_id(int(user_id_str))
        if not user:
            raise UserNotFoundError(user_id_str)

        user.hashed_password = self._hasher.hash(new_password)
        await self._users.update(user)
        await self._cache.delete(cache_key)
