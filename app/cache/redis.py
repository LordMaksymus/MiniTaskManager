import json
import logging
from uuid import uuid4

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.config import get_settings

logger = logging.getLogger(__name__)

GENERATION_KEY = "minitaskmanager:cache:generation"

# A write may invalidate the cache after a reader has already queried PostgreSQL.
# Compare the generation and populate the cache in the same Redis operation.
SET_IF_CURRENT = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
    return redis.call('SET', KEYS[2], ARGV[2], 'EX', ARGV[3])
end
"""


class RedisCacheBackend:
    def __init__(self):
        settings = get_settings()
        self.redis = Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=1,
            socket_timeout=1,
        )
        self.cache_ttl_seconds = settings.CACHE_TTL_SECONDS

    async def set(
        self, key: str, value: dict | list, generation: str | None
    ) -> None:
        if generation is None:
            return

        try:
            await self.redis.eval(
                SET_IF_CURRENT,
                2,
                GENERATION_KEY,
                key,
                generation,
                json.dumps(value),
                self.cache_ttl_seconds,
            )
        except RedisError:
            logger.warning("Failed to populate cache")

    async def get(self, key: str) -> tuple[dict | list | None, str | None]:
        try:
            cached, generation = await self.redis.mget(key, GENERATION_KEY)
            if cached is not None:
                return json.loads(cached), generation

            if generation is None:
                initial_generation = uuid4().hex
                existing_generation = await self.redis.set(
                    GENERATION_KEY, initial_generation, nx=True, get=True
                )
                generation = existing_generation or initial_generation
            return None, generation
        except (RedisError, json.JSONDecodeError):
            logger.warning("Failed to read cache")
            return None, None

    async def delete(self, *keys: str) -> None:
        try:
            async with self.redis.pipeline(transaction=True) as transaction:
                transaction.set(GENERATION_KEY, uuid4().hex)
                transaction.delete(*keys)
                await transaction.execute()
        except RedisError:
            logger.warning("Failed to invalidate cache")

    async def close(self) -> None:
        await self.redis.aclose()
