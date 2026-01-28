import base64
import typing as tp

from fastapi import HTTPException, Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from taskiq_dashboard.infrastructure import get_settings


class AccessTokenMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: tp.Callable[[Request], tp.Awaitable[Response]]) -> Response:
        if not request.url.path.startswith('/api/'):
            return await call_next(request)

        token = request.headers.get('access-token')
        if not token:
            raise HTTPException(status_code=401, detail='Missing or invalid Authorization header')

        settings = get_settings()
        if settings.api.token.get_secret_value() != token:
            raise HTTPException(status_code=401, detail='Invalid access token')
        return await call_next(request)


class BasicAuthMiddleware(BaseHTTPMiddleware):
    PUBLIC_ROUTES = ["/static", "/api/"]
    
    # This is the title that appears in the browser popup
    REALM = "Taskiq Dashboard"

    async def dispatch(self, request: Request, call_next):
        if any(request.url.path.startswith(route) for route in self.PUBLIC_ROUTES):
            return await call_next(request)

        # Get credentials from app state (set by TaskiqDashboard)
        username = getattr(request.app.state, "basic_auth_username", None)
        password = getattr(request.app.state, "basic_auth_password", None)
        
        # If credentials not configured, allow access (backward compatibility)
        if username is None or password is None:
            return await call_next(request)

        auth_header = request.headers.get("Authorization")

        # 1. If no header, ask for login
        if not auth_header:
            return self._unauthorized_response()

        try:
            scheme, credentials = auth_header.split()
            if scheme.lower() != 'basic':
                return self._unauthorized_response()
            
            decoded = base64.b64decode(credentials).decode("utf-8")
            provided_username, provided_password = decoded.split(":", 1)
        except Exception:
            return self._unauthorized_response()

        # 2. Check credentials
        if provided_username == username and provided_password == password:
            return await call_next(request)
        
        # 3. If wrong, return unauthorized again (this triggers the "Error" behavior)
        return self._unauthorized_response(is_error=True)

    def _unauthorized_response(self, is_error=False):
        """Helper to create the 401 response."""
        # This content shows up ON THE PAGE if the user clicks 'Cancel' 
        # or fails too many times.
        content = "Invalid username or password. Please refresh to try again." if is_error else "Unauthorized"
        
        return Response(
            content=content,
            status_code=401,
            headers={
                "WWW-Authenticate": f'Basic realm="{self.REALM}"',
                "Content-Type": "text/plain"
            },
        )