import json
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.user_session_enums import UserSessionMappingState, UserSessionState
from app.core.error_handler import AppValidationError
from app.core.redis_cache import redis_cache
from app.extensions.base_command import BaseCommand
from app.services.auth.commands.get_tenant_user_permissions import GetTenantUserPermissions
from app.services.auth.helper.auth_helper import max_session_limit_reached
from app.services.auth.schemas.get_tenant_user_permissions import GetTenantUserPermissionsRequest
from app.services.tenant.commands.get_tenant_user_navigation_preferences import (
    GetTenantUserNavPreference,
)
from app.services.tenant.commands.get_tenant_user_platform_modes import GetTenantUserPlatformModes
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.get_tenant_user_nav_preference import (
    GetTenantUserNavPreferenceRequest,
)
from app.services.users.models.user_session import UserSession
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.repositories.user_session_repository import UserSessionRepository
from app.services.users.schemas.get_user_session import GetUserSessionRequest


class GetUserSession(BaseCommand):
    def __init__(self, payload: GetUserSessionRequest, db_session: AsyncSession):
        self.payload = payload
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)
        self.user_session_repo = UserSessionRepository(db_session=db_session)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)
        self.platform_mode = payload.platform_mode

    async def execute(self) -> dict[str, Any]:
        cached_session = await self._find_cached_session()

        if cached_session:
            current_platform_mode = cached_session.get("current_platform_mode") if cached_session else None

            tenant_user_permissions = await self._get_user_permissions(
                user_id=self.payload.user_id, current_platform_mode=current_platform_mode)
            cached_session["permissions"] = tenant_user_permissions
            return cached_session

        session = await self.__find_session_or_raise()

        tenant_user = await self._find_tenant_user_or_raise(session.user_id)

        self._validate_tenant_user_login(tenant_user)

        allowed_platform_modes = tenant_user.allowed_platform_modes or []

        self.platform_mode = self._get_platform_mode(
            allowed_platform_modes
        ) if self.platform_mode is None else self.platform_mode

        self._validate_platform_mode(allowed_platform_modes)

        tenant_entities = await self.tenant_entity_repo.find_all_entity_by_tenant_user(
            tenant_user=tenant_user
        )

        if self.platform_mode == PlatformModes.LOGISTICS.value and not tenant_entities:
            raise AppValidationError("No tenant entities found for the tenant user in logistics mode")

        if self.platform_mode == PlatformModes.LOGISTICS.value and self.payload.tenant_entity_id:
            tenant_entities = [
                entity for entity in tenant_entities
                if entity.id == self.payload.tenant_entity_id
            ]

            if not tenant_entities:
                raise AppValidationError("No matching tenant entity found for the provided ID")

        response = await self._generate_response(session, tenant_user, tenant_entities, self.platform_mode)

        return response

    def _get_cached_key(self) -> str:
        user_id = self.payload.user_id
        session_id = getattr(self.payload, 'session_id', None)
        platform_mode = getattr(self.payload, 'platform_mode', None)
        tenant_entity_id = getattr(self.payload, 'tenant_entity_id', None)

        if platform_mode == PlatformModes.ADMIN_CENTER.value:
            tenant_entity_id = None

        if session_id is None:
            raise AppValidationError("Session ID is required for caching")

        return f"user:{user_id}:user_session:{session_id}:{tenant_entity_id}"

    async def _find_cached_session(self) -> dict[str, Any]:
        cached_key = self._get_cached_key()
        cached_session_raw = await redis_cache.get(cached_key)
        if cached_session_raw is None:
            return {}
        cached_session: dict[str, Any] = json.loads(cached_session_raw)
        return cached_session

    async def __find_session_or_raise(self) -> UserSession:
        session_id = getattr(self.payload, 'session_id', None)
        if session_id is None or not isinstance(session_id, int):
            raise AppValidationError("Session ID must be provided and must be an integer")
        session = await self.user_session_repo.find_user_session_with_mapping(session_id)

        if session is None:
            raise AppValidationError("User session not found")

        if str(session.state) != UserSessionState.ACTIVE.value:
            raise AppValidationError("User session is not active")

        expires_at_val = getattr(session, 'expires_at', None)

        if isinstance(expires_at_val, datetime) and expires_at_val < datetime.now(timezone.utc):
            raise AppValidationError("User session has expired")

        return session

    async def _find_tenant_user_or_raise(self, user_id) -> Any:
        tenant_user = await self.tenant_user_repo.find_tenant_user_with_user(user_id=user_id)

        if tenant_user is None:
            raise AppValidationError("Tenant user not found for the session user")

        return tenant_user

    @staticmethod
    def _validate_tenant_user_login(tenant_user) -> None:
        if not tenant_user.can_login():
            raise AppValidationError("Tenant user is not allowed to login")

    def _validate_platform_mode(self, allowed_platform_modes: list[str]) -> None:
        if self.platform_mode is None:
            raise AppValidationError("Platform mode is required for session validation")

        if self.platform_mode not in allowed_platform_modes:
            raise AppValidationError(
                f"Platform mode {self.platform_mode} is not allowed for this tenant user")

    def _validate_session_mapping(self, session: UserSession) -> None:
        mappings = session.user_session_mappings

        for mapping in mappings:
            platform_mode_val = getattr(mapping, "platform_mode", None)
            state_val = getattr(mapping, "state", None)

            if (
                    platform_mode_val == self.platform_mode
                    and str(state_val) == UserSessionMappingState.ACTIVE.value
            ):
                return

        raise AppValidationError(
            f"No active session mapping found for platform mode {self.platform_mode}")

    @staticmethod
    def _get_platform_mode(allowed_platform_modes: list[str]) -> str:
        if PlatformModes.ADMIN_CENTER.value in allowed_platform_modes:
            return PlatformModes.ADMIN_CENTER.value
        elif PlatformModes.LOGISTICS.value in allowed_platform_modes:
            return PlatformModes.LOGISTICS.value
        else:
            return PlatformModes.ANALYTICS.value

    async def _generate_response(
            self, session: UserSession, tenant_user: TenantUser, tenant_entities, current_platform_mode
    ) -> dict[str, Any]:
        tenant_entities = [
            entity.to_dict() if hasattr(entity, "to_dict") else entity.__dict__
            for entity in tenant_entities
        ]

        navigation_preferences = {}

        if tenant_user:
            navigation_preferences = await self.get_navigation_preferences(tenant_user)

        allowed_platform_modes = await GetTenantUserPlatformModes(
            db_session=self.db_session, tenant_user_id=tenant_user.id
        ).run()

        await self.set_default_tenant_entity(tenant_entities, navigation_preferences)

        active_session_counts = await self.user_session_repo.get_user_active_session_counts(
            user_id=tenant_user.user_id)
        is_max_session_limit_reached = max_session_limit_reached(active_session_counts)

        tenant_user_data = tenant_user.to_dict()
        tenant_user_data["allowed_platform_modes"] = allowed_platform_modes

        response = {
            "session": session.to_dict() if hasattr(session, "to_dict") else session.__dict__,
            "tenant_user": tenant_user_data,
            "user": tenant_user.user.to_dict() if hasattr(tenant_user.user, "to_dict") else tenant_user.user.__dict__,
            "tenant_entities": tenant_entities,
            "navigation_preferences": navigation_preferences,
            "active_session_counts": active_session_counts,
            "is_max_session_limit_reached": is_max_session_limit_reached,
            "current_platform_mode": current_platform_mode,
            "permissions": await self._get_user_permissions(
                user_id=tenant_user.user_id, current_platform_mode=current_platform_mode
            ),
        }

        await redis_cache.set(self._get_cached_key(), json.dumps(response, default=str))

        return response

    async def get_navigation_preferences(self, tenant_user: TenantUser) -> dict[str, Any]:
        request_dto = GetTenantUserNavPreferenceRequest(tenant_user_id=tenant_user.id)
        get_tenant_user_service = GetTenantUserNavPreference(request_dto=request_dto, db_session=self.db_session)
        response = await get_tenant_user_service.execute()

        return {
            k: (v.to_dict() if hasattr(v, "to_dict") else v.dict() if hasattr(v, "dict") else v)
            for k, v in response.preferences.items()
        }

    async def set_default_tenant_entity(self, tenant_entities, navigation_preferences):
        tenant_entity_id = navigation_preferences.get('logistics', {}).get('tenant_entity_id')

        is_default_entity_set = False
        if tenant_entity_id:
            for entity in tenant_entities:
                if (entity["id"] == tenant_entity_id):
                    entity["is_default"] = True
                    is_default_entity_set = True
                    break

        if not is_default_entity_set and tenant_entities:
            tenant_entities[0]["is_default"] = True

        return tenant_entities

    async def _get_user_permissions(self, user_id: int, current_platform_mode):
        return {}
        if current_platform_mode == PlatformModes.ADMIN_CENTER.value:
            tenant_entity_id = None
        else:
            tenant_entity_id = self.payload.tenant_entity_id

        dto = GetTenantUserPermissionsRequest.model_validate({
            "user_id": user_id,
            "platform_mode": current_platform_mode,
            "tenant_entity_id": tenant_entity_id
        })

        result = await GetTenantUserPermissions(db_session=self.db_session, request_dto=dto).run()

        return result.data
