import json
from typing import Any

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.core.config import settings
from app.core.database import get_db
from app.core.jwt_auth import JwtAuthToken
from app.core.redis_cache import redis_cache
from app.services.users.commands.get_user_session import GetUserSession
from app.services.users.schemas.get_user_session import GetUserSessionRequest


class AuthHandler:
    def __init__(self):
        self.security = HTTPBearer(auto_error=False)

    async def __call__(
            self,
            request: Request,
            db_session: AsyncSession = Depends(get_db),
            credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer(auto_error=False)),
            x_platform: str = Header(default="tenant", description="Platform identifier (e.g. 'tenant')")
    ):
        request_path = request.url.path

        path_info = self._parse_path(request_path)
        api_config = await self._load_api_config(
            path_info["service_name"], path_info["api_name"], request_path
        )

        self._validate_http_method(request.method, api_config.get("method"))
        self._validate_platform_access(x_platform, api_config.get("platforms", {}))

        await self._handle_auth(
            request=request,
            db_session=db_session,
            api_config=api_config,
            platform=x_platform,
            credentials=credentials,
            api_name=path_info["api_name"]
        )

        request.state.db_session = db_session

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
            raise HTTPException(
                status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
                detail=f"Method mismatch: expected {expected_method.upper()}, got {request_method.upper()}"
            )

    @staticmethod
    def _validate_platform_access(platform: str, platform_config: dict[str, Any]) -> None:
        if platform_config:
            allowed = [
                p for p, cfg in platform_config.items()
                if isinstance(cfg, dict) and cfg.get("allowed", False)
            ]
            if platform and platform not in allowed:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied: Platform not allowed"
                )

    async def _handle_auth(
            self,
            request: Request,
            db_session: AsyncSession,
            api_config: dict[str, Any],
            platform: str,
            credentials: HTTPAuthorizationCredentials,
            api_name: str
    ) -> None:
        access_type = api_config.get("access_type", "public")

        if access_type == "private":
            if not credentials:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authorization credentials missing"
                )

            if credentials.scheme.lower() != "bearer":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Invalid authentication scheme"
                )

            token = credentials.credentials
            decoded_data = self._decode_token(token)

            request.state.user_id = decoded_data.get("user_id")
            request.state.session_id = decoded_data.get("user_session_id")

            if api_name != "get_user_session":
                await self._validate_user_session(db_session, decoded_data, platform)

    @staticmethod
    def _decode_token(token: str) -> dict[str, Any]:
        try:
            decoded = JwtAuthToken.decode_access_token(token)
            if not decoded:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
            return decoded
        except Exception as e:
            logger.warning(f"Token decode error: {e!s}")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

    @staticmethod
    async def _validate_user_session(db_session: AsyncSession, decoded_data: dict[str, Any], platform: str) -> None:
        session_id = decoded_data.get("user_session_id")

        if not session_id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session ID missing from token")

        try:

            payload = GetUserSessionRequest(session_id=session_id)
            session_data = await GetUserSession(payload=payload, db_session=db_session).execute()

            if session_data.get("platform") != platform:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Platform mismatch")
        except Exception as e:
            logger.warning(f"Session validation failed: {e!s}")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session")

    @staticmethod
    async def _load_api_config(service_name: str, api_name: str, path: str) -> dict[str, Any]:
        if not service_name or not api_name:
            raise HTTPException(status_code=400, detail="Service name and API name required")

        redis_key = f"api_config:{path}"

        try:
            cached_config = await redis_cache.get(redis_key)
            if cached_config:
                return json.loads(cached_config)
        except Exception as e:
            logger.warning(f"Failed to fetch config from Redis: {e!s}")

        config_path = f"app/configs/apis/{service_name}_api.json"

        try:
            with open(config_path, encoding="utf-8") as f:
                config_json = json.load(f)

            api_config = config_json.get(api_name)
            if not api_config:
                raise HTTPException(status_code=404, detail=f"API config for '{api_name}' not found")

            if settings.is_production:
                try:
                    await redis_cache.set(redis_key, json.dumps(api_config), 3600)
                except Exception as e:
                    logger.warning(f"Failed to cache config: {e!s}")

            return api_config
        except FileNotFoundError:
            raise HTTPException(status_code=404, detail=f"API config file not found: {config_path}")
        except json.JSONDecodeError as e:
            raise HTTPException(status_code=500, detail=f"Invalid JSON in config: {e!s}")
