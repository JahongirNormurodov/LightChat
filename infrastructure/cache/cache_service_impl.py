from typing import Optional

from app.interfaces.services.cache_service import ICacheService
from infrastructure.cache.redis_client import RedisClient


class CacheServiceImpl(ICacheService):

    def __init__(self, client: RedisClient) -> None:
        self._r = client

    async def get(self, key: str) -> Optional[str]:
        return await self._r.get(key)

    async def set(self, key: str, value: str, ttl_seconds: int = 300) -> None:
        await self._r.set(key, value, ttl_seconds=ttl_seconds)

    async def delete(self, key: str) -> None:
        await self._r.delete(key)

    async def exists(self, key: str) -> bool:
        return await self._r.exists(key)

    async def ping(self) -> bool:
        return await self._r.ping()
