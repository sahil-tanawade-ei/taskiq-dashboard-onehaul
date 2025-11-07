from loguru import logger
from starlette.middleware.httpsredirect import HTTPSRedirectMiddleware

from app.core.config import settings


def add_https_redirect_middleware(app):
    if settings.is_production:
        app.add_middleware(HTTPSRedirectMiddleware)
        logger.info("HTTPS redirect middleware enabled (production mode).")
    elif settings.is_staging:
        app.add_middleware(HTTPSRedirectMiddleware)
        logger.info("HTTPS redirect middleware enabled (staging mode).")
    elif settings.is_development:
        logger.info("HTTPS redirect middleware not enabled (development mode).")
