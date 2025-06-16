from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

from fastapi import FastAPI
from app.api_router import router
from app.core.redis_cache import redis_cache

# Middleware setup
from app.middlewares.cors import add_cors_middleware
from app.middlewares.gzip import add_gzip_middleware
from app.middlewares.https_redirect import add_https_redirect_middleware
from app.middlewares.logging import add_logging_middleware
from app.middlewares.security_headers import add_security_headers_middleware
from app.middlewares.trusted_host import add_trusted_host_middleware

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    await redis_cache.connect()
    yield
    await redis_cache.disconnect()


# Initialize FastAPI application
app = FastAPI(
    title="OneHaul API",
    description="Backend service for OneHaul platform",
    version="1.0.0",
    lifespan=lifespan
)

# Register middlewares (order matters)
add_logging_middleware(app)
add_trusted_host_middleware(app)
add_https_redirect_middleware(app)
add_cors_middleware(app)
add_gzip_middleware(app)
add_security_headers_middleware(app)

# Include API routers
app.include_router(router)


# Health check endpoint
@app.get("/ping", tags=["Health"])
async def ping():
    return {"ping": "pinged successfully", "status": "healthy"}
