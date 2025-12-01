import json
from pathlib import Path
from typing import Any

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.user_session_enums import ApiConfigConstants
from app.core.error_handler import (
    AppAuthenticationError,
    AppAuthorizationError,
    AppBusinessLogicError,
    AppNotFoundError,
    AppValidationError,
)
from app.core.jwt_auth import JwtAuthToken
from app.core.redis_cache import redis_cache
from app.core.request_context import add_context_headers
from app.db.primary_db.engine import get_primary_db
from app.services.auth.helper.auth_helper import max_session_limit_reached
from app.services.tenant.repositories.tenant_repository import TenantRepository
from app.services.tenant.schemas.tenant_schema import TenantRead
from app.services.users.commands.get_user_session import GetUserSession
from app.services.users.repositories.user_session_repository import UserSessionRepository
from app.services.users.schemas.get_user_session import GetUserSessionRequest


class PathInfo:
    def __init__(self, service_name: str, api_name: str):
        self.service_name = service_name
        self.api_name = api_name


class AuthHandler:
    def __init__(self):
        self.security = HTTPBearer(auto_error=False)
        self._config_cache: dict[str, dict[str, Any]] = {}
        self._config_cache_ttl = 24 * 3600

    async def __call__(
            self,
            request: Request,
            db_session: AsyncSession = Depends(get_primary_db),
            credentials: HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),
            x_tenant: str | None = Header(alias="x-tenant"),
            x_platform_mode: PlatformModes | None = Header(default=None, alias="x-platform-mode"),
            x_tenant_entity: str | None = Header(default=None, alias="x-tenant-entity")

    ):
        request_path = request.url.path
        path_info = self._parse_path(request_path)

        api_config = await self._load_api_config(path_info, request_path)

        self._validate_http_method(request.method, api_config.get("method"))

        request.state.db_session = db_session

        request.state.platform_mode = x_platform_mode.value if x_platform_mode else None

        request.state.current_tenant = await self.get_current_tenant(
            db_session=db_session, x_tenant=x_tenant
        )

        add_context_headers({"x-tenant-oh-id": request.state.current_tenant.oh_tenant_id,
                             "tenant_id": request.state.current_tenant.id,
                             "tenant_entity_id": x_tenant_entity})

        request.state.current_tenant_entity_id = x_tenant_entity

        await self._handle_auth(
            request=request, db_session=db_session, api_config=api_config, credentials=credentials,
            path_info=path_info, platform_mode=x_platform_mode
        )

        if db_session.in_transaction():
            await db_session.rollback()

    @staticmethod
    def _parse_path(path: str) -> PathInfo:
        if not path or path == "/":
            raise AppValidationError("Invalid API path")

        path_segments = path.strip("/").split("/")

        if len(path_segments) < 2:
            raise AppValidationError(
                "API path must contain service and API name"
            )

        return PathInfo(service_name=path_segments[-2], api_name=path_segments[-1])

    @staticmethod
    def _validate_http_method(request_method: str, expected_method: str | None) -> None:
        if expected_method and expected_method.upper() != request_method.upper():
            raise AppAuthorizationError(
                f"Method {request_method.upper()} not allowed. Expected: {expected_method.upper()}"
            )

    @staticmethod
    def _validate_platform_mode_access(platform_mode: str, api_config: dict[str, Any]) -> None:
        allowed_all_platform_modes = api_config.get("allowed_all_platform_modes", False)

        if allowed_all_platform_modes:
            return

        platform_modes_config = api_config.get("platform_modes", {})

        if not platform_mode:
            raise AppAuthorizationError("Platform mode required for private API access")

        allowed_modes = [
            mode for mode, config in platform_modes_config.items()
            if isinstance(config, dict) and config.get("allowed", False)
        ]

        if platform_mode not in allowed_modes:
            raise AppAuthorizationError(
                f"Platform mode '{platform_mode}' not allowed. "
                f"Allowed modes: {', '.join(allowed_modes)}"
            )

    async def _handle_auth(
            self,
            request: Request,
            db_session: AsyncSession,
            api_config: dict[str, Any],
            credentials: HTTPAuthorizationCredentials | None,
            path_info: PathInfo,
            platform_mode: PlatformModes | None
    ) -> None:
        access_type = api_config.get("access_type", "public")

        if access_type == "public":
            return

        if access_type == "private":
            await self._handle_private_api_auth(
                request, db_session, api_config, credentials, path_info, platform_mode
            )
        else:
            raise AppBusinessLogicError(f"Unknown access type: {access_type}")

    async def _handle_private_api_auth(
            self,
            request: Request,
            db_session: AsyncSession,
            api_config: dict[str, Any],
            credentials: HTTPAuthorizationCredentials | None,
            path_info: PathInfo,
            platform_mode: PlatformModes | None
    ) -> None:
        if not credentials or not credentials.credentials:
            raise AppAuthenticationError("Authorization credentials required")

        if credentials.scheme.lower() != "bearer":
            raise AppAuthenticationError("Bearer token required")

        decoded_data = self._decode_token(credentials.credentials)

        user_id = decoded_data.get("user_id")
        session_id = decoded_data.get("user_session_id")

        if not user_id or not session_id:
            raise AppAuthenticationError("Invalid token: missing information")

        is_max_session_limit_reached = False

        if not api_config.get('skip_max_session_check', False):
            is_max_session_limit_reached = await self.check_max_session_limit_reached(db_session=db_session,
                                                                                      user_id=user_id)

        if is_max_session_limit_reached:
            raise AppAuthenticationError("Maximum session limit reached. Please logout from other sessions.")

        request.state.user_id = user_id
        request.state.session_id = session_id

        self._validate_platform_mode_access(request.state.platform_mode, api_config)

        if path_info.api_name != "get_user_session":
            await self._validate_user_session(request, db_session, decoded_data, platform_mode, api_config)

    @staticmethod
    async def get_current_tenant(
            db_session: AsyncSession, x_tenant: str | None = Header(alias="x-tenant")
    ) -> TenantRead:
        tenant_repo = TenantRepository(db_session)

        current_tenant = await tenant_repo.find_by_subdomain(x_tenant)

        if not current_tenant:
            raise AppAuthorizationError(f"Tenant with subdomain '{x_tenant}' not found")

        tenant_read = TenantRead.model_validate(current_tenant)

        return tenant_read

    @staticmethod
    def _decode_token(token: str) -> dict[str, Any]:
        try:
            decoded = JwtAuthToken.decode_access_token(token)

            if not decoded:
                raise AppAuthenticationError("Invalid token")

            return decoded
        except Exception as e:

            logger.warning(f"Token decode error: {e}")
            raise AppAuthenticationError("Invalid or expired token")

    async def _validate_user_session(
            self,
            request: Request,
            db_session: AsyncSession,
            decoded_data: dict[str, Any],
            platform_mode: PlatformModes | None,
            api_config: dict[str, Any]
    ) -> None:
        session_id = decoded_data.get("user_session_id")
        user_id = decoded_data.get("user_id")

        payload = GetUserSessionRequest(
            session_id=session_id, platform_mode=platform_mode,
            tenant_entity_id=request.state.current_tenant_entity_id,
            user_id=user_id
        )

        session_data = await GetUserSession(payload=payload, db_session=db_session).execute()

        current_tenant_user = session_data.get("tenant_user")

        request.state.current_user = session_data.get("user")
        request.state.current_tenant_user = current_tenant_user

        if not api_config.get(ApiConfigConstants.SKIP_TOTOP_AUTHENTICATION.value, False):
            if decoded_data.get('verify_totp') and not session_data.get('session').get('is_totp_verified'):
                raise AppAuthenticationError(
                    "TOTP verification is mandatory for the user"
                )

        if not api_config.get("allowed_all_platform_modes", False) and request.state.platform_mode not in \
                current_tenant_user["allowed_platform_modes"]:
            raise AppAuthenticationError(
                f"Platform mode '{request.state.platform_mode}' not allowed for user"
            )

        user_has_permission = await self.has_permissions(
            api_config=api_config, session_data=session_data, request=request
        )

        if not user_has_permission:
            raise AppAuthorizationError("User does not have required permissions for this API")

    async def _load_api_config(self, path_info: PathInfo, request_path: str) -> dict[str, Any]:
        if not path_info.service_name or not path_info.api_name:
            raise AppValidationError(
                "Service name and API name required"
            )

        redis_key = f"api_config:{request_path}"

        cached_config = await self._get_from_redis_cache(redis_key)

        if cached_config:
            return cached_config

        config = await self._load_config_from_file(path_info)

        await self._set_redis_cache(redis_key, config)

        return config

    @staticmethod
    async def _get_from_redis_cache(redis_key: str) -> dict[str, Any] | None:
        try:
            cached_config = await redis_cache.get(redis_key)
            if cached_config:
                return json.loads(cached_config)
        except Exception as e:
            logger.warning(f"Failed to fetch config from Redis: {e}")
        return None

    async def _set_redis_cache(self, redis_key: str, config: dict[str, Any]) -> None:
        try:
            await redis_cache.set(redis_key, json.dumps(config), self._config_cache_ttl)
        except Exception as e:
            logger.warning(f"Failed to cache config in Redis: {e}")

    @staticmethod
    async def _load_config_from_file(path_info: PathInfo) -> dict[str, Any]:
        config_path = Path(f"app/configs/apis/{path_info.service_name}_api.json")

        if not config_path.exists():
            raise AppNotFoundError(
                f"API config file not found: {config_path}"
            )

        try:
            with open(config_path, encoding="utf-8") as f:
                config_json = json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in config file {config_path}: {e}")
            raise AppValidationError(f"Invalid JSON in config file: {e}")
        except Exception as e:
            logger.error(f"Failed to read config file {config_path}: {e}")
            raise AppBusinessLogicError(f"Failed to read config file: {e}")

        api_config = config_json.get(path_info.api_name)
        if not api_config:
            raise AppNotFoundError(
                f"API config for '{path_info.api_name}' not found in {config_path}"
            )

        return api_config

    async def check_max_session_limit_reached(self, db_session, user_id: int) -> bool:
        user_session_repo = UserSessionRepository(db_session=db_session)
        active_session_counts = await user_session_repo.get_user_active_session_counts(
            user_id=user_id)

        return max_session_limit_reached(active_session_counts)

    @staticmethod
    async def has_permissions(
            api_config: dict[str, Any],
            session_data: dict[str, Any],
            request: Request
    ) -> bool:
        return True
        data_scope_rank = {"member": 1, "manager": 2, "admin": 3, "superadmin": 4}

        required_permissions = api_config.get("permissions", {})

        if not required_permissions:
            return True

        any_permission_groups = required_permissions.get("any", [])

        if not any_permission_groups:
            return True

        role_permissions_map = {}
        role_data_scope_map = {}
        role_entity_map = {}

        for role_key, role_data in session_data.get("permissions", {}).items():
            perm_keys = {p["permission_key"] for p in role_data.get("permissions", [])}
            role_permissions_map[role_key] = perm_keys

            role_detail = role_data.get("role_detail", {})
            scope = role_detail.get("data_scope", "member")
            role_data_scope_map[role_key] = data_scope_rank.get(scope, 1)

            role_entity_map[role_key] = role_detail.get("tenant_entity_ids")

        all_contributing_roles: set[str] = set()

        for group in any_permission_groups:
            required_all = group.get("all", [])

            group_contrib_roles = set()
            group_is_valid = True

            for req_perm in required_all:
                roles_with_perm = [
                    role_key
                    for role_key, perms in role_permissions_map.items()
                    if req_perm in perms
                ]

                if not roles_with_perm:
                    group_is_valid = False
                    break

                group_contrib_roles.update(roles_with_perm)

            if group_is_valid:
                all_contributing_roles.update(group_contrib_roles)

        if not all_contributing_roles:
            return False

        best_data_scope_rank = max(
            role_data_scope_map[r] for r in all_contributing_roles
        )

        final_scope = next(
            scope for scope, rank in data_scope_rank.items()
            if rank == best_data_scope_rank
        )

        accessible_entities = {
            entity_id
            for r in all_contributing_roles
            if role_entity_map[r] is not None
            for entity_id in role_entity_map[r]
        }

        request.state.permission_data_scope = final_scope
        request.state.accessible_tenant_entity_ids = list(accessible_entities)

        return True
