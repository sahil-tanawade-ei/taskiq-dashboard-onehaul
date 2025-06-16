import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from app.core.config import settings

logger = logging.getLogger('Request Log')

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        try:
            response: Response = await call_next(request)
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            logger.error(f"{request.method} {request.url.path} FAILED - {duration:.2f}ms")
            raise e

        duration = (time.time() - start_time) * 1000
        status_code = response.status_code

        if settings.is_development:
            logger.info(f"{request.method} {request.url.path} [{status_code}] - {duration:.2f}ms")
        elif settings.is_production:
            if status_code >= 500:
                logger.error(f"{request.method} {request.url.path} [{status_code}] - {duration:.2f}ms")
            elif status_code >= 400:
                logger.warning(f"{request.method} {request.url.path} [{status_code}] - {duration:.2f}ms")
            else:
                logger.info(f"{request.method} {request.url.path} [{status_code}] - {duration:.2f}ms")
        else:
            logger.debug(f"{request.method} {request.url.path} [{status_code}] - {duration:.2f}ms")

        return response

def add_logging_middleware(app):
    app.add_middleware(LoggingMiddleware)