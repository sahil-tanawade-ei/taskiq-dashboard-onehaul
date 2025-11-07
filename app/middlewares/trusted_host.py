from loguru import logger
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import settings


def add_trusted_host_middleware(app):
    if settings.is_production:
        allowed_hosts = ["onehaul.io", "*.onehaul.io"]
        logger.info(f"Trusted hosts for production: {allowed_hosts}")

    elif settings.is_staging:
        allowed_hosts = ["onehaul.dev", "*.onehaul.dev"]
        logger.info(f"Trusted hosts for staging: {allowed_hosts}")

    elif settings.is_development:
        allowed_hosts = ["localhost", "127.0.0.1", "*"]
        logger.info(f"Trusted hosts for development: {allowed_hosts}")

    else:
        allowed_hosts = ["*"]
        logger.warning("Fallback trusted hosts configuration used: ['*'] (undefined environment)")

    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=allowed_hosts
    )
