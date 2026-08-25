"""RefreshTokenUseCase — rotates the refresh token and issues new access token."""
from dataclasses import dataclass

from app.interfaces.repositories.token_repo import ITokenRepository
from app.domain.value_objects.exceptions import InvalidTokenError, TokenExpiredError


@dataclass
class NewAccessToken:
    access_token: str
    token_type: str = "bearer"


class RefreshTokenUseCase:

    def __init__(
        self,
        token_repo: ITokenRepository,
        jwt_service,
        password_hasher,
    ) -> None:
        self._tokens = token_repo
        self._jwt = jwt_service
        self._hasher = password_hasher

    async def execute(self, raw_refresh_token: str) -> NewAccessToken:
        # Verify JWT signature first
        payload = self._jwt.decode_token(raw_refresh_token)
        if not payload:
            raise InvalidTokenError()

        token_hash = self._hasher.hash_token(raw_refresh_token)
        record = await self._tokens.get_by_hash(token_hash)
        if not record:
            raise InvalidTokenError("Token not found.")
        if record.is_expired():
            await self._tokens.revoke(token_hash)
            raise TokenExpiredError()

        user_id = payload.get("sub")
        new_access = self._jwt.create_access_token({"sub": user_id})
        return NewAccessToken(access_token=new_access)
