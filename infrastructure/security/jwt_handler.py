from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt


class JwtService:

    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        access_expire_minutes: int = 30,
        refresh_expire_days: int = 7,
    ) -> None:
        self._secret = secret_key
        self._algo = algorithm
        self._access_exp = access_expire_minutes
        self._refresh_exp = refresh_expire_days

    # ── Helpers ───────────────────────────────────────────────────────────

    def _encode(self, payload: dict) -> str:
        return jwt.encode(payload, self._secret, algorithm=self._algo)

    def _decode(self, token: str) -> Optional[dict]:
        try:
            return jwt.decode(token, self._secret, algorithms=[self._algo])
        except jwt.PyJWTError:
            return None

    # ── Public API ────────────────────────────────────────────────────────

    def create_access_token(
        self,
        data: dict,
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=self._access_exp)
        to_encode.update({"exp": expire, "type": "access"})
        return self._encode(to_encode)

    def create_refresh_token(
        self,
        data: dict,
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(days=self._refresh_exp)
        to_encode.update({"exp": expire, "type": "refresh"})
        return self._encode(to_encode)

    def decode_token(self, token: str) -> Optional[dict]:
        return self._decode(token)

    def verify_access_token(self, token: str) -> Optional[str]:
        try:
            payload = jwt.decode(
                token,
                self._secret,
                algorithms=[self._algo],
                options={"require": ["exp", "sub"]},
            )
            # Refresh token yoki boshqa turdagi tokenlarni rad etish
            if payload.get("type") != "access":
                return None
            return payload.get("sub")
        except jwt.PyJWTError:
            return None

    def get_subject(self, token: str) -> Optional[str]:
        payload = self._decode(token)
        if not payload:
            return None
        return payload.get("sub")
