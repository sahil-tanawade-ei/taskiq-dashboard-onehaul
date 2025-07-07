import redis.asyncio as redis
from redis.asyncio.client import Redis

from app.core.config import settings


class RedisCache:
    def __init__(self):
        self.redis: Redis | None = None
        self.expire = settings.redis.EXPIRE_IN_SECONDS
        self.redis_url: str = settings.redis.REDIS_URL

    async def connect(self) -> None:
        self.redis = redis.from_url(self.redis_url)

    async def disconnect(self) -> None:
        if self.redis:
            await self.redis.close()

    async def get(self, key: str) -> str | None:
        if not self.redis:
            raise ConnectionError("Redis is not connected.")
        value = await self.redis.get(key)

        return value.decode() if value else None

    async def set(self, key: str, value: str, expire: int | None = None) -> None:
        if not self.redis:
            raise ConnectionError("Redis is not connected.")
        expire_time = expire if expire is not None else self.expire
        return await self.redis.set(key, value, ex=expire_time)

    async def delete(self, key: str) -> None:
        if not self.redis:
            raise ConnectionError("Redis is not connected.")
        return await self.redis.delete(key)


redis_cache = RedisCache()
