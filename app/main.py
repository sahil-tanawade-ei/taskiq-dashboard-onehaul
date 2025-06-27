from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api_router import router
from app.core.error_handler import register_exception_handlers

# ------------------------- Standard Setup -------------------------
from app.core.log_config import logger
from app.core.redis_cache import redis_cache
from app.middlewares.api_handler import add_api_handler_middleware

# ------------------------- Middleware Setup -------------------------
from app.middlewares.cors import add_cors_middleware
from app.middlewares.gzip import add_gzip_middleware
from app.middlewares.https_redirect import add_https_redirect_middleware
from app.middlewares.logging import add_logging_middleware
from app.middlewares.security_headers import add_security_headers_middleware
from app.middlewares.trusted_host import add_trusted_host_middleware

# ------------------------- Lifespan Events -------------------------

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

# ------------------------- Middleware Registration -------------------------

add_logging_middleware(app)
add_trusted_host_middleware(app)
add_https_redirect_middleware(app)
add_cors_middleware(app)
add_gzip_middleware(app)
add_security_headers_middleware(app)
add_api_handler_middleware(app)

# ------------------------- Exception Handling -------------------------

register_exception_handlers(app)

# ------------------------- API Routes -------------------------

app.include_router(router)


# ------------------------- Health Check -------------------------

@app.get("/ping", tags=["Health"])
async def ping():
    return {"ping": "pinged successfully", "status": "healthy"}
