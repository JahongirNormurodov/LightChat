"""LogoutUseCase — revokes the user's refresh token."""
from app.interfaces.repositories.token_repo import ITokenRepository
from app.domain.value_objects.exceptions import InvalidTokenError


class LogoutUseCase:

    def __init__(self, token_repo: ITokenRepository, password_hasher) -> None:
        self._tokens = token_repo
        self._hasher = password_hasher

    async def execute(self, raw_refresh_token: str) -> None:
        token_hash = self._hasher.hash_token(raw_refresh_token)
        record = await self._tokens.get_by_hash(token_hash)
        if not record:
            raise InvalidTokenError("Refresh token not recognised.")
        await self._tokens.revoke(token_hash)
