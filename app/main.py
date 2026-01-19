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
from app.tkq import broker


def import_primary_db_models():
    from app.core.model_importer import import_all_models
    import_all_models()


def import_utility_db_models():
    from utility_app.core.model_importer import import_all_models
    import_all_models()


import_primary_db_models()
import_utility_db_models()


# Disable taskiq_redis logging
logger.disable("taskiq_redis")


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    try:
        logger.info("Connecting to Redis cache...")
        await redis_cache.connect()

        if not broker.is_worker_process:
            await broker.startup()

        logger.info("Services connected successfully.")

        await redis_cache.flush_by_prefix("api_config")
        await redis_cache.flush_by_prefix("user_session:")
        logger.info("Redis cache flushed - keys: api_config, user_session.")

        yield

    except Exception as e:
        logger.error(f"Error during lifespan startup: {e}")
        raise

    finally:
        try:
            logger.info("Disconnecting services...")

            if not broker.is_worker_process:
                await broker.shutdown()

            await redis_cache.disconnect()
            logger.info("Services disconnected cleanup complete.")
        except Exception as e:
            logger.error(f"Error during disconnection: {e}")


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

    setup_middlewares(app_instance)

    register_exception_handlers(app_instance)

    app_instance.include_router(router)
    app_instance.include_router(health_router.router)

    return app_instance


app = create_app()
