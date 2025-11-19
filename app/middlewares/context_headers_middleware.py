from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.request_context import store_context_headers, add_context_headers


class ContextHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        incoming_headers = {k.lower(): str(v) for k, v in request.headers.items()}

        store_context_headers(incoming_headers)

        if "x-tenant" in incoming_headers:
            add_context_headers({"x-tenant": incoming_headers["x-tenant"]})

        response = await call_next(request)
        return response


def context_headers_middleware(app):
    app.add_middleware(ContextHeadersMiddleware)
