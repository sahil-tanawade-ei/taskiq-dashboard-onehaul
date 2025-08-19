from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from loguru import logger

from app import health_router
from app.api_router import router
from app.core.config import settings
from app.core.error_handler import register_exception_handlers
from app.core.log_config import logger
from app.core.redis_cache import redis_cache
from app.middlewares.setup import setup_middlewares


def import_primary_db_models():
    from app.core.model_importer import import_all_models
    import_all_models()


def import_utility_db_models():
    from utility_app.core.model_importer import import_all_models
    import_all_models()


import_primary_db_models()
import_utility_db_models()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    try:
        logger.info("Connecting to Redis cache...")
        await redis_cache.connect()
        logger.info("Redis cache connected.")
        await redis_cache.flush_by_prefix("api_config")
        await redis_cache.flush_by_prefix("user_session:")
        logger.info("Redis cache flushed - keys: api_config.")

        yield

    except Exception as e:
        logger.error(f"Error during Redis connection: {e}")
        raise

    finally:
        try:
            logger.info("Disconnecting from Redis cache...")
            await redis_cache.disconnect()
            logger.info("Redis cache disconnected.")
        except Exception as e:
            logger.error(f"Error during Redis disconnection: {e}")


def create_app() -> FastAPI:
    docs_url = None if settings.is_production else "/docs"
    redoc_url = None if settings.is_production else "/redoc"

    app_instance = FastAPI(
        title=settings.APP_NAME,
        version=settings.VERSION,
        lifespan=lifespan,
        docs_url=docs_url,
        redoc_url=redoc_url
    )

    # Middleware setup
    setup_middlewares(app_instance)

    # Exception handlers
    register_exception_handlers(app_instance)

    # Routers
    app_instance.include_router(router)
    app_instance.include_router(health_router.router)

    return app_instance


app = create_app()
