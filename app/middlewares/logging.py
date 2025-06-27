import time
import traceback

from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        try:
            response: Response = await call_next(request)
        except Exception as e:
            duration = (time.time() - start_time) * 1000

            logger.error(
                "{method} {path} FAILED - {duration:.2f}ms\n{traceback}",
                method=request.method,
                path=request.url.path,
                duration=duration,
                traceback=traceback.format_exc()
            )

            raise e

        duration = (time.time() - start_time) * 1000
        status_code = response.status_code

        log_kwargs = {
            "method": request.method,
            "path": request.url.path,
            "status": status_code,
            "duration": duration,
            "client": request.client.host,
        }

        if status_code >= 500:
            logger.error("{method} {path} [{status}] - {duration:.2f}ms", **log_kwargs)
        elif status_code >= 400:
            logger.warning("{method} {path} [{status}] - {duration:.2f}ms", **log_kwargs)
        else:
            logger.info("{method} {path} [{status}] - {duration:.2f}ms", **log_kwargs)

        return response


def add_logging_middleware(app):
    app.add_middleware(LoggingMiddleware)
