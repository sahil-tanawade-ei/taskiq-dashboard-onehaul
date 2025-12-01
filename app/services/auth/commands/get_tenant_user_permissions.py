import json
from copy import deepcopy
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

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
            .options(selectinload(TenantUserRole.tenant_product_seat))
            .where(
                TenantUserRole.user_id == self.request_dto.user_id,
                TenantUserRole.state == TenantUserState.ACTIVE.value,
                TenantUserRole.platform_mode == self.request_dto.platform_mode,
            )
        )

        if self.request_dto.tenant_entity_id is not None:
            query = query.where(TenantUserRole.tenant_entity_id == self.request_dto.tenant_entity_id)

        tenant_user_roles = await self.tenant_user_role_repo.execute_query(query)

        permissions_map: dict[str, Any] = {}

        for role in tenant_user_roles:
            oh_role_id = role.oh_role_id
            role_key = f"role_{oh_role_id}"

            tenant_product_seat = role.tenant_product_seat
            product_seat_id = tenant_product_seat.oh_product_seat_id if tenant_product_seat else None

            raw_role_permissions = await self._get_permissions_for_role(oh_role_id)
            role_permissions = deepcopy(raw_role_permissions)

            new_tenant_ids = role_permissions["role_detail"].get("tenant_entity_ids") or []
            if role.tenant_entity_id:
                new_tenant_ids.append(role.tenant_entity_id)
            role_permissions["role_detail"]["tenant_entity_ids"] = new_tenant_ids

            if product_seat_id:
                role_permissions["permissions"] = [
                    perm
                    for perm in role_permissions["permissions"]
                    if perm["product_seat_ids"] is None
                       or product_seat_id in perm["product_seat_ids"]
                ]

            if role_key in permissions_map:
                existing = permissions_map[role_key]

                old_ids = existing["role_detail"].get("tenant_entity_ids") or []
                merged_ids = list(set(old_ids + new_tenant_ids))
                existing["role_detail"]["tenant_entity_ids"] = merged_ids

                existing_perms = existing["permissions"]
                new_perms = role_permissions["permissions"]

                merged_perms_dict = {
                    perm["permission_key"]: perm
                    for perm in (existing_perms + new_perms)
                }
                existing["permissions"] = list(merged_perms_dict.values())

            else:
                permissions_map[role_key] = role_permissions

        return GetTenantUserPermissionsResponse(data=permissions_map)

    async def _get_permissions_for_role(self, role_id: int) -> dict[str, Any]:
        cache_key = self._cached_key(role_id)

        cached = await redis_cache.get_without_namespace(cache_key)
        if cached:
            return json.loads(cached)

        response = await self.admin_client.get(
            path="resources/get_resource_role_permissions",
            params={"role_id": role_id},
        )

        return response

    @staticmethod
    def _cached_key(role_id: int) -> str:
        return f"admin:resource_role_permissions:{role_id}"
