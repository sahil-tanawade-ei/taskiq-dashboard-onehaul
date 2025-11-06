import json

from app.core.redis_cache import redis_cache


class RmsRedisHelper:
    def __init__(self, rate_detail_id, key):
        self.rate_detail_id = rate_detail_id
        self.key = key
        self.redis_key = self.get_rates_processing_count_key()

    async def set_redis_counts(self, dto):
        value = json.dumps(dto.to_dict())
        await redis_cache.set(self.redis_key, value)

    async def flush_redis_counts(self):
        await redis_cache.delete(self.redis_key)

    def get_rates_processing_count_key(self):
        return f"{self.rate_detail_id}-{self.key}"
