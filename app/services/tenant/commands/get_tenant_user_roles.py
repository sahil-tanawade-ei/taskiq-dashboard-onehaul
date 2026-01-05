from collections import defaultdict

from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import MaxPageLimit
from app.constants.enums.tenant_enums import TenantUserRoleState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.auth.commands.list_resource_roles import ListResourceRoles
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.repositories.tenant_user_role_repository import TenantUserRoleRepository
from app.services.tenant.schemas.get_tenant_user_roles import (
    GetTenantUserRolesRequest,
    GetTenantUserRolesResponse,
    ResponseRole,
    ResponseTenantUserRole,
)


class GetTenantUserRoles(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: GetTenantUserRolesRequest):
        super().__init__(db_session=db_session, request_dto=request_dto, with_transaction=False)

        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.tenant_user_role_repo = TenantUserRoleRepository(db_session=db_session)
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)

    async def execute(self) -> GetTenantUserRolesResponse:
        tenant_user = await self.tenant_user_repo.find_by_id(self.request_dto.tenant_user_id)

        if not tenant_user:
            raise AppValidationError(details={"tenant_user_id": "Tenant user not found."})

        tenant_user_roles = await self._get_tenant_user_roles()

        role_details_map = await self._get_role_details_map(tenant_user_roles)

        entity_map = await self._get_entities_map(tenant_user_roles)

        response_data = self._build_response(tenant_user_roles, role_details_map, entity_map)

        return GetTenantUserRolesResponse(data=response_data)

    async def _get_tenant_user_roles(self):
        return await self.tenant_user_role_repo.find_multiples(
            {
                "tenant_user_id": self.request_dto.tenant_user_id,
                "platform_mode": self.request_dto.platform_mode,
                "state": TenantUserRoleState.ACTIVE.value,
            }
        )

    async def _get_role_details_map(self, tenant_user_roles):
        role_ids = list({tur.oh_role_id for tur in tenant_user_roles})
        if not role_ids:
            return {}

        command = ListResourceRoles(
            db_session=self.db_session,
            request_dto={"filters": {"id": role_ids}, "page_limit": MaxPageLimit.MAX.value},
        )
        roles_details = await command.run()

        return {role["id"]: role for role in roles_details["data"]}

    async def _get_entities_map(self, tenant_user_roles):
        entity_ids = list({tur.tenant_entity_id for tur in tenant_user_roles})
        if not entity_ids:
            return {}

        entities = await self.tenant_entity_repo.where_in('id', entity_ids)
        return {entity.id: entity for entity in entities}

    @staticmethod
    def _build_response(tenant_user_roles, roles_map, entity_map):
        grouped: dict[int, dict] = defaultdict(lambda: {"role_detail": None, "entities": []})

        for tur in tenant_user_roles:
            role_detail = roles_map.get(tur.oh_role_id)
            if not role_detail:
                continue

            group = grouped[tur.oh_role_id]

            if group["role_detail"] is None:
                # Handle case where functions might be None or missing
                functions = role_detail.get("functions") or []
                group["role_detail"] = ResponseRole(
                    id=role_detail["id"],
                    display_name=role_detail["display_name"],
                    data_scope=tur.data_scope,
                    functions=functions,
                )

            entity = entity_map.get(tur.tenant_entity_id)
            if entity:
                group["entities"].append(entity)

        return [
            ResponseTenantUserRole(
                role_detail=group["role_detail"],
                entities=group["entities"],
            )
            for group in grouped.values()
        ]
