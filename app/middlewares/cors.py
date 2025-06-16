from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


def add_cors_middleware(app):
    cors_config = {
        "allow_credentials": True,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }

    if settings.is_production:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["https://onehaul.io"],
            allow_origin_regex=r"https://.*\.onehaul\.io",
            **cors_config
        )
        logger.info("CORS configured for production.")
    elif settings.is_development:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=[
                "http://localhost:3000",
                "http://127.0.0.1:3000",
                "http://localhost",
                "http://127.0.0.1",
            ],
            **cors_config
        )
        logger.info("CORS configured for development.")
    else:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=[],
            **cors_config
        )
        logger.warning("CORS configured with no allowed origins (fallback).")
