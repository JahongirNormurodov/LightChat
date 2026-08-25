"""LoginUseCase — authenticates user and issues JWT pair."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.interfaces.repositories.token_repo import ITokenRepository
from app.interfaces.repositories.user_repo import IUserRepository
from app.domain.value_objects.exceptions import InvalidCredentialsError


@dataclass
class TokenPair:
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginUseCase:

    def __init__(
        self,
        user_repo: IUserRepository,
        token_repo: ITokenRepository,
        jwt_service,
        password_hasher,
        refresh_expire_days: int = 7,
    ) -> None:
        self._users = user_repo
        self._tokens = token_repo
        self._jwt = jwt_service
        self._hasher = password_hasher
        self._refresh_days = refresh_expire_days

    async def execute(self, email: str, password: str) -> TokenPair:
        user = await self._users.get_by_email(email)
        if not user or not self._hasher.verify(password, user.hashed_password):
            raise InvalidCredentialsError()

        access_token = self._jwt.create_access_token({"sub": str(user.id)})
        raw_refresh = self._jwt.create_refresh_token({"sub": str(user.id)})
        token_hash = self._hasher.hash_token(raw_refresh)

        expires_at = datetime.utcnow() + timedelta(days=self._refresh_days)
        await self._tokens.create(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )

        return TokenPair(
            access_token=access_token,
            refresh_token=raw_refresh,
        )
