import json
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.tenant_enums import TenantUserState
from app.core.redis_cache import redis_cache
from app.extensions.base_command import AsyncBaseCommand
from app.internal.clients.admin_service_client import AdminServiceClient

from app.services.auth.schemas.get_tenant_user_permissions import (
    GetTenantUserPermissionsRequest,
    GetTenantUserPermissionsResponse,
)
from app.services.tenant.models.tenant_user_role import TenantUserRole
from app.services.tenant.repositories.tenant_user_role_repository import TenantUserRoleRepository


class GetTenantUserPermissions(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: GetTenantUserPermissionsRequest):
        super().__init__(db_session=db_session, request_dto=request_dto, with_transaction=False)
        self.tenant_user_role_repo = TenantUserRoleRepository(db_session=db_session)
        self.admin_client = AdminServiceClient()

    async def execute(self) -> GetTenantUserPermissionsResponse:
        query = (
            select(TenantUserRole)
            .where(
                TenantUserRole.user_id == self.request_dto.user_id,
                TenantUserRole.state == TenantUserState.ACTIVE.value,
                TenantUserRole.platform_mode == self.request_dto.platform_mode,
            )
        )

        tenant_user_roles = await self.tenant_user_role_repo.execute_query(query)

        permissions_map: dict[str, Any] = {}

        for role in tenant_user_roles:
            oh_role_id = role.oh_role_id
            role_permissions = await self._get_permissions_for_role(oh_role_id)
            #filter only permission keys which are statisy product seat part
            permissions_map[f"role_{oh_role_id}"] = role_permissions

        return GetTenantUserPermissionsResponse(data=permissions_map)

    async def _get_permissions_for_role(self, role_id: int) -> dict[str, Any]:
        cached_key = self._cached_key(role_id)

        cached_data = await redis_cache.get_without_namespace(cached_key)

        if cached_data:
            return json.loads(cached_data)

        response = await self.admin_client.get(
            path="resources/get_resource_role_permissions",
            params={"role_id": role_id},
        )

        return response

    @staticmethod
    def _cached_key(role_id: int) -> str:
        return f"admin:resource_role_permissions:{role_id}"
