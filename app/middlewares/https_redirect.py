from starlette.middleware.httpsredirect import HTTPSRedirectMiddleware
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


def add_https_redirect_middleware(app):
    if settings.is_production:
        app.add_middleware(HTTPSRedirectMiddleware)
    elif settings.is_development:
        logger.info("HTTPS redirect middleware not enabled (non-production).")
    else:
        app.add_middleware(HTTPSRedirectMiddleware)
