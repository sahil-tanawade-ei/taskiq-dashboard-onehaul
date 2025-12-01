import redis.asyncio as redis
from redis.asyncio.client import Redis

from app.core.config import settings
from app.core.request_context import get_context_headers


class RedisCache:
    def __init__(self):
        self.redis: Redis | None = None
        self.expire = settings.redis.EXPIRE_IN_SECONDS
        self.redis_url: str = settings.redis.REDIS_URL

    def _format_key(self, key: str) -> str:
        namespace = "eagleinbrit"
        context_headers = get_context_headers()

        if context_headers:
            tenant = context_headers.get("x-tenant")
            if tenant:
                namespace = tenant

        return f"{namespace}:{key}"

    async def connect(self) -> None:
        self.redis = redis.from_url(self.redis_url)

    async def disconnect(self) -> None:
        if self.redis:
            await self.redis.close()
            self.redis = None

    async def get(self, key: str) -> str | None:
        if not self.redis:
            try:
                await self.connect()
            except Exception as e:
                raise ConnectionError(f"Redis is not connected: {e}")
        key = self._format_key(key)
        value = await self.redis.get(key)
        return value.decode() if value else None

    async def get_without_namespace(self, key: str) -> str | None:
        if not self.redis:
            try:
                await self.connect()
            except Exception as e:
                raise ConnectionError(f"Redis is not connected: {e}")
        value = await self.redis.get(key)
        return value.decode() if value else None

    async def set(self, key: str, value: str, expire: int | None = None) -> None:
        if not self.redis:
            try:
                await self.connect()
            except Exception as e:
                raise ConnectionError(f"Redis is not connected: {e}")
        key = self._format_key(key)
        expire_time = expire if expire is not None else self.expire
        await self.redis.set(key, value, ex=expire_time)

    async def delete(self, key: str) -> None:
        if not self.redis:
            try:
                await self.connect()
            except Exception as e:
                raise ConnectionError(f"Redis is not connected: {e}")
        key = self._format_key(key)
        await self.redis.delete(key)

    async def flush_by_prefix(self, prefix: str = "*") -> None:
        if not self.redis:
            try:
                await self.connect()
            except Exception as e:
                raise ConnectionError(f"Redis is not connected: {e}")
        namespaced_prefix = self._format_key(prefix.rstrip("*")) + "*"
        keys = await self.redis.keys(namespaced_prefix)
        if keys:
            await self.redis.delete(*keys)


redis_cache = RedisCache()
