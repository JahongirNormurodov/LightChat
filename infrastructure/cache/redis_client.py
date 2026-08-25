"""Async Redis client wrapper."""
from typing import Any

import redis.asyncio as aioredis
from loguru import logger


class RedisClient:

    def __init__(self, url: str) -> None:
        self._url = url
        self._client: aioredis.Redis | None = None

    async def connect(self) -> None:
        """Redis klientini ishga tushirish va ulanishni tekshirish."""
        if self._client is None:
            self._client = aioredis.from_url(
                self._url,
                encoding="utf-8",
                decode_responses=True,
            )
            # Ulanish chindan ham mavjudligini tekshirish
            await self._client.ping()

    async def disconnect(self) -> None:
        """Ulanishni xavfsiz yopish."""
        if self._client:
            await self._client.aclose()
            self._client = None

    @property
    def client(self) -> aioredis.Redis:
        """Klient ulanmagan bo'lsa, aniq xatolik qaytarish (Type-safety uchun)."""
        if self._client is None:
            raise RuntimeError("RedisClient ga hali ulanilmagan. Avval await connect() ni chaqiring.")
        return self._client

    async def ping(self) -> bool:
        if self._client is None:
            return False
        try:
            return await self._client.ping()
        except Exception as e:
            logger.error(f"Redis ping failed: {e}")
            return False

    # ── Low-level passthrough ─────────────────────────────────────────────

    async def get(self, key: str) -> str | None:
        return await self.client.get(key)

    async def set(self, key: str, value: str | Any, ttl_seconds: int = 300) -> None:
        await self.client.set(key, value, ex=ttl_seconds)

    async def delete(self, key: str) -> bool:
        return bool(await self.client.delete(key))

    async def exists(self, key: str) -> bool:
        return bool(await self.client.exists(key))
