from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.core.config import settings


def add_cors_middleware(app):
    cors_config = {
        "allow_credentials": True,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }

    if settings.is_production:
        allow_origins = ["https://onehaul.io"]
        allow_origin_regex = r"https://.*\.onehaul\.io"

        logger.info(f"CORS configured for production: origins={allow_origins}, regex={allow_origin_regex}")

        app.add_middleware(
            CORSMiddleware,
            allow_origins=allow_origins,
            allow_origin_regex=allow_origin_regex,
            **cors_config
        )

    elif settings.is_development:
        allow_origins = [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost",
            "http://127.0.0.1",
        ]

        logger.info(f"CORS configured for development: origins={allow_origins}")

        app.add_middleware(
            CORSMiddleware,
            allow_origins=allow_origins,
            **cors_config
        )

    else:
        allow_origins = []
        logger.warning("CORS fallback mode: no allowed origins configured.")

        app.add_middleware(
            CORSMiddleware,
            allow_origins=allow_origins,
            **cors_config
        )
