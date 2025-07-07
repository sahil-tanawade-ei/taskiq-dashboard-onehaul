from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import health_router
from app.api_router import router
from app.core.error_handler import register_exception_handlers

from app.core.log_config import logger
from app.core.redis_cache import redis_cache

from app.middlewares.setup import setup_middlewares


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Connecting to Redis cache...")
    await redis_cache.connect()
    logger.info("Redis cache connected.")

    yield

    logger.info("Disconnecting from Redis cache...")
    await redis_cache.disconnect()
    logger.info("Redis cache disconnected.")


# ------------------------- FastAPI App Setup -------------------------

app = FastAPI(
    title="OneHaul API",
    description="Backend service for OneHaul platform",
    version="1.0.0",
    lifespan=lifespan
)

# ------------------------- Middleware Setup -------------------------
setup_middlewares(app)

# ------------------------- Exception Handling -------------------------

register_exception_handlers(app)

# ------------------------- API Routes -------------------------

app.include_router(router)

# ------------------------- Health Check -------------------------

app.include_router(health_router.router)
