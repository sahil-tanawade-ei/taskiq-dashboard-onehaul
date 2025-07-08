import json
from fastapi import HTTPException
from typing import Any

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.status import (
    HTTP_401_UNAUTHORIZED,
    HTTP_403_FORBIDDEN,
    HTTP_405_METHOD_NOT_ALLOWED,
)

from app.core.config import settings
from app.core.database import async_session
from app.core.jwt_auth import JwtAuthToken
from app.core.redis_cache import redis_cache
from app.services.users.apis.get_user_session import GetUserSession, GetUserSessionRequest

EXCLUDED_PATHS = ["/health", "/status", "/ping", "/docs", "/openapi.json", "/favicon.ico", "/redoc"]


class ApiHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method == "OPTIONS":
            return await call_next(request)
        try:
            async with async_session() as db_session:
                request.state.db_session = db_session

                try:
                    if f"/{request.url.path.split('/')[-1]}" in EXCLUDED_PATHS or request.url.path.startswith(
                            "/.well-known/") or request.url.path.startswith(
                        "/internal/") or request.url.path.startswith("/health/"):
                        return await call_next(request)

                    path_info = self._parse_path(request.url.path)

                    api_config = await self._load_api_config(
                        path_info["service_name"], path_info["api_name"], request.url.path
                    )

                    self._validate_http_method(request.method, api_config.get("method"))

                    platform = request.headers.get("X-Platform", "")

                    self._validate_platform_access(platform, api_config.get("platforms", {}))

                    await self._handle_auth(request, db_session, api_config, platform, path_info["api_name"])

                    return await call_next(request)

                except ApiHandlerError as e:
                    logger.warning(f"ApiHandler error: {e.message}")
                    return self._create_error_response(e.message, e.status_code)
                except Exception as e:
                    logger.error(f"Unexpected error in ApiHandler: {e!s}", exc_info=True)
                    return self._create_error_response("Internal server error", 500)
                finally:
                    logger.info("Finished handling ApiHandler And Db session closed")
        except Exception as e:
            import traceback
            traceback.print_exc()
            from starlette.responses import JSONResponse
            return JSONResponse(
                status_code=500,
                content={"detail": f"Middleware error: {e!s}"}
            )

    @staticmethod
    def _parse_path(path: str) -> dict[str, str]:
        path_segments = path.strip("/").split("/")
        return {
            "service_name": path_segments[0] if len(path_segments) > 0 else "",
            "api_name": path_segments[1] if len(path_segments) > 1 else ""
        }

    @staticmethod
    def _validate_http_method(request_method: str, expected_method: str | None) -> None:
        if expected_method and expected_method.upper() != request_method.upper():
            raise MethodNotAllowedError(
                f"Method mismatch: expected {expected_method.upper()}, got {request_method.upper()}")

    @staticmethod
    def _validate_platform_access(platform: str, platform_config: dict[str, Any]) -> None:
        if platform_config:
            allowed_platforms = [
                p_type for p_type, cfg in platform_config.items()
                if isinstance(cfg, dict) and cfg.get("allowed", False)
            ]
            if platform and platform not in allowed_platforms:
                raise AuthorizationError("Access denied: Platform not allowed to access this API")

    async def _handle_auth(
            self, request: Request, db_session: AsyncSession, api_config: dict[str, Any], platform: str, api_name: str
    ) -> None:
        access_type = api_config.get("access_type", "public")
        if access_type == "private":
            token = self._extract_token(request)
            decoded_data = self._decode_token(token)

            request.state.user_id = decoded_data.get("user_id")
            request.state.session_id = decoded_data.get("user_session_id")

            if api_name != "get_user_session":
                await self._validate_user_session(db_session, decoded_data, platform)

    @staticmethod
    def _extract_token(request: Request) -> str:
        auth_header = request.headers.get("Authorization", "")
        if not auth_header:
            raise AuthenticationError("Authorization header is missing")
        return auth_header[7:].strip() if auth_header.startswith("Bearer ") else auth_header.strip()

    @staticmethod
    def _decode_token(token: str) -> dict[str, Any]:
        try:
            decoded_data = JwtAuthToken.decode_access_token(token)
            if not decoded_data:
                raise AuthenticationError("Invalid token")
            return decoded_data
        except Exception as e:
            logger.debug(f"Token decode error: {e!s}")
            msg = f"Token decode error: {e!s}"
            raise HTTPException(status_code=401, detail=str(msg))

    @staticmethod
    async def _validate_user_session(db_session: AsyncSession, decoded_data: dict[str, Any],
                                     platform: str) -> None:

        session_id = decoded_data.get("user_session_id")

        if not session_id:
            raise AuthenticationError("Session ID missing from token")
        try:
            session_payload = GetUserSessionRequest.model_validate({"session_id": session_id})
            session_data = await GetUserSession(payload=session_payload, db_session=db_session).execute()

            if session_data.get("platform") != platform:
                raise AuthorizationError("Platform mismatch in session data")

        except Exception as e:
            logger.warning(f"Session validation failed: {e!s}")
            raise AuthenticationError("Invalid or expired session")

    @staticmethod
    async def _load_api_config(service_name: str, api_name: str, path: str) -> dict[
        str, Any]:
        if not service_name or not api_name:
            raise ConfigurationError("Service name and API name are required")

        redis_key = f"api_config:{path}"

        try:
            cached_config = await redis_cache.get(redis_key)
            if cached_config:
                return json.loads(cached_config)
        except Exception as e:
            logger.warning(f"Failed to load config from cache: {e!s}")

        config_path = f"app/configs/apis/{service_name}_api.json"

        try:
            with open(config_path, encoding="utf-8") as f:
                config_json = json.load(f)
            api_config = config_json.get(api_name)
            if not api_config:
                raise ConfigurationError(f"API config for '{api_name}' not found in '{config_path}'")
            try:
                if settings.is_production:
                    await redis_cache.set(redis_key, json.dumps(api_config), 3600)
            except Exception as e:
                logger.warning(f"Failed to cache config: {e!s}")
            return api_config
        except FileNotFoundError:
            raise ConfigurationError(f"API config file not found: {config_path}")
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Invalid JSON in config file {config_path}: {e!s}")

    @staticmethod
    def _create_error_response(message: str, status_code: int) -> JSONResponse:
        return JSONResponse(
            status_code=status_code,
            content={"error": True, "message": message, "status_code": status_code}
        )


class ApiHandlerError(Exception):
    def __init__(self, message: str, status_code: int = HTTP_403_FORBIDDEN):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class AuthenticationError(ApiHandlerError):
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, HTTP_401_UNAUTHORIZED)


class AuthorizationError(ApiHandlerError):
    def __init__(self, message: str = "Access denied"):
        super().__init__(message, HTTP_403_FORBIDDEN)


class MethodNotAllowedError(ApiHandlerError):
    def __init__(self, message: str = "Method not allowed"):
        super().__init__(message, HTTP_405_METHOD_NOT_ALLOWED)


class ConfigurationError(ApiHandlerError):
    pass


def add_api_handler_middleware(app):
    app.add_middleware(ApiHandlerMiddleware)
    logger.info("ApiHandlerMiddleware initialized")
