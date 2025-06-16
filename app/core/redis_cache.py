import redis.asyncio as redis
from redis.asyncio.client import Redis
from typing import Optional
from app.core.config import settings


class RedisCache:
    def __init__(self):
        self.redis: Optional[Redis] = None
        self.host = settings.redis.HOST
        self.port = settings.redis.PORT
        self.db = settings.redis.DB
        self.expire = settings.redis.EXPIRE_IN_SECONDS

    async def connect(self) -> None:
        self.redis = redis.Redis(
            host=self.host,
            port=self.port,
            db=self.db,
            decode_responses=True,
        )

    async def disconnect(self) -> None:
        if self.redis:
            await self.redis.close()

    async def get(self, key: str) -> Optional[str]:
        if not self.redis:
            raise ConnectionError("Redis is not connected.")
        return await self.redis.get(key)

    async def set(self, key: str, value: str, expire: Optional[int] = None) -> None:
        if not self.redis:
            raise ConnectionError("Redis is not connected.")
        expire_time = expire if expire is not None else self.expire
        return await self.redis.set(key, value, ex=expire_time)

    async def delete(self, key: str) -> None:
        if not self.redis:
            raise ConnectionError("Redis is not connected.")
        return await self.redis.delete(key)


redis_cache = RedisCache()
