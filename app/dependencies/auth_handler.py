import json
from typing import Any, Dict, Optional
from pathlib import Path

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.global_enums import PlatformModes
from app.core.database import get_db
from app.core.jwt_auth import JwtAuthToken
from app.core.redis_cache import redis_cache
from app.services.users.commands.get_user_session import GetUserSession
from app.services.users.schemas.get_user_session import GetUserSessionRequest


class AuthenticationError(HTTPException):
    def __init__(self, detail: str, status_code: int = status.HTTP_401_UNAUTHORIZED):
        super().__init__(status_code=status_code, detail=detail)


class AuthorizationError(HTTPException):
    def __init__(self, detail: str, status_code: int = status.HTTP_403_FORBIDDEN):
        super().__init__(status_code=status_code, detail=detail)


class ConfigurationError(HTTPException):
    def __init__(self, detail: str, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR):
        super().__init__(status_code=status_code, detail=detail)


class PathInfo:
    def __init__(self, service_name: str, api_name: str):
        self.service_name = service_name
        self.api_name = api_name


class AuthHandler:
    def __init__(self):
        self.security = HTTPBearer(auto_error=False)
        self._config_cache: Dict[str, Dict[str, Any]] = {}
        self._config_cache_ttl = 24 * 3600  # 24 hours

    async def __call__(
            self,
            request: Request,
            db_session: AsyncSession = Depends(get_db),
            credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False)),
            x_platform_mode: Optional[PlatformModes] = Header(
                default=PlatformModes.ADMIN_CENTER.value,
                description="Platform mode (e.g. 'admin_center')",
                alias="x-platform-mode"
            )
    ):
        request_path = request.url.path
        path_info = self._parse_path(request_path)

        api_config = await self._load_api_config(path_info, request_path)

        self._validate_http_method(request.method, api_config.get("method"))

        # Handle authentication and authorization
        await self._handle_auth(
            request=request, db_session=db_session, api_config=api_config, credentials=credentials,
            path_info=path_info, platform_mode=x_platform_mode
        )

        request.state.db_session = db_session
        request.state.platform_mode = x_platform_mode

    @staticmethod
    def _parse_path(path: str) -> PathInfo:
        if not path or path == "/":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid API path")

        path_segments = path.strip("/").split("/")

        if len(path_segments) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="API path must contain service and API name"
            )

        return PathInfo(service_name=path_segments[0], api_name=path_segments[1])

    @staticmethod
    def _validate_http_method(request_method: str, expected_method: Optional[str]) -> None:
        if expected_method and expected_method.upper() != request_method.upper():
            raise HTTPException(
                status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
                detail=f"Method {request_method.upper()} not allowed. Expected: {expected_method.upper()}"
            )

    @staticmethod
    def _validate_platform_mode_access(
            platform_mode: Optional[PlatformModes], api_config: Dict[str, Any]
    ) -> None:
        allowed_all_platform_modes = api_config.get("allowed_all_platform_modes", False)

        if allowed_all_platform_modes:
            return

        platform_modes_config = api_config.get("platform_modes", {})

        if not platform_mode:
            raise AuthorizationError("Platform mode required for private API access")

        allowed_modes = [
            mode for mode, config in platform_modes_config.items()
            if isinstance(config, dict) and config.get("allowed", False)
        ]

        if platform_mode.value not in allowed_modes:
            raise AuthorizationError(
                f"Platform mode '{platform_mode.value}' not allowed. "
                f"Allowed modes: {', '.join(allowed_modes)}"
            )

    async def _handle_auth(
            self,
            request: Request,
            db_session: AsyncSession,
            api_config: Dict[str, Any],
            credentials: Optional[HTTPAuthorizationCredentials],
            path_info: PathInfo,
            platform_mode: Optional[PlatformModes]
    ) -> None:
        access_type = api_config.get("access_type", "public")

        if access_type == "public":
            return

        if access_type == "private":
            await self._handle_private_api_auth(
                request, db_session, api_config, credentials, path_info, platform_mode
            )
        else:
            raise ConfigurationError(f"Unknown access type: {access_type}")

    async def _handle_private_api_auth(
            self,
            request: Request,
            db_session: AsyncSession,
            api_config: Dict[str, Any],
            credentials: Optional[HTTPAuthorizationCredentials],
            path_info: PathInfo,
            platform_mode: Optional[PlatformModes]
    ) -> None:
        self._validate_platform_mode_access(platform_mode, api_config)

        if not credentials or not credentials.credentials:
            raise AuthenticationError("Authorization credentials required")

        if credentials.scheme.lower() != "bearer":
            raise AuthenticationError("Bearer token required")

        decoded_data = self._decode_token(credentials.credentials)

        user_id = decoded_data.get("user_id")
        session_id = decoded_data.get("user_session_id")

        if not user_id or not session_id:
            raise AuthenticationError("Invalid token: missing information")

        request.state.user_id = user_id
        request.state.session_id = session_id

        if path_info.api_name != "get_user_session":
            await self._validate_user_session(request, db_session, decoded_data, platform_mode)

    @staticmethod
    def _decode_token(token: str) -> Dict[str, Any]:
        try:
            decoded = JwtAuthToken.decode_access_token(token)

            if not decoded:
                raise AuthenticationError("Invalid token")

            return decoded
        except Exception as e:
            logger.warning(f"Token decode error: {e}")
            raise AuthenticationError("Invalid or expired token")

    @staticmethod
    async def _validate_user_session(
            request: Request,
            db_session: AsyncSession,
            decoded_data: Dict[str, Any],
            platform_mode: Optional[PlatformModes]
    ) -> None:
        session_id = decoded_data.get("user_session_id")
        user_id = decoded_data.get("user_id")

        if platform_mode is None:
            raise AuthorizationError("Platform mode required for session validation")

        redis_key = f"user_session:{session_id}:{platform_mode.value}"

        try:
            cached_session = await redis_cache.get(redis_key)

            if cached_session:
                session_data = json.loads(cached_session)
            else:
                payload = GetUserSessionRequest(session_id=session_id, platform_mode=platform_mode)
                session_data = await GetUserSession(payload=payload, db_session=db_session).execute()

                await redis_cache.set(redis_key, json.dumps(session_data, default=str), expire=3600 * 8)

            request.state.current_user = session_data.get("user")
            request.state.current_tenant_user = session_data.get("tenant_user")

        except ValueError as e:
            logger.warning(f"Session validation error: {e}")
            raise AuthorizationError(f"Session validation failed: {e}")
        except Exception as e:
            logger.warning(f"Session validation failed: {e}")
            raise AuthenticationError("Invalid or expired session")

    async def _load_api_config(self, path_info: PathInfo, request_path: str) -> Dict[str, Any]:
        if not path_info.service_name or not path_info.api_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Service name and API name required"
            )

        redis_key = f"api_config:{request_path}"

        cached_config = await self._get_from_redis_cache(redis_key)

        if cached_config:
            return cached_config

        config = await self._load_config_from_file(path_info)

        await self._set_redis_cache(redis_key, config)

        return config

    @staticmethod
    async def _get_from_redis_cache(redis_key: str) -> Optional[Dict[str, Any]]:
        try:
            cached_config = await redis_cache.get(redis_key)
            if cached_config:
                return json.loads(cached_config)
        except Exception as e:
            logger.warning(f"Failed to fetch config from Redis: {e}")
        return None

    async def _set_redis_cache(self, redis_key: str, config: Dict[str, Any]) -> None:
        try:
            await redis_cache.set(redis_key, json.dumps(config), self._config_cache_ttl)
        except Exception as e:
            logger.warning(f"Failed to cache config in Redis: {e}")

    @staticmethod
    async def _load_config_from_file(path_info: PathInfo) -> Dict[str, Any]:
        config_path = Path(f"app/configs/apis/{path_info.service_name}_api.json")

        if not config_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"API config file not found: {config_path}"
            )

        try:
            with open(config_path, encoding="utf-8") as f:
                config_json = json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in config file {config_path}: {e}")
            raise ConfigurationError(f"Invalid JSON in config file: {e}")
        except Exception as e:
            logger.error(f"Failed to read config file {config_path}: {e}")
            raise ConfigurationError(f"Failed to read config file: {e}")

        api_config = config_json.get(path_info.api_name)
        if not api_config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"API config for '{path_info.api_name}' not found in {config_path}"
            )

        return api_config
