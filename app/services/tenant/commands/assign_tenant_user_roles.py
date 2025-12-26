from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import TenantUserRoleState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.commands.create_tenant_user_role import CreateTenantUserRole
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.repositories.tenant_user_role_repository import TenantUserRoleRepository
from app.services.tenant.schemas.assign_tenant_user_roles import (
    AssignTenantUserRolesRequest,
    AssignTenantUserRolesResponse,
    RequestTenantUserRoleAction,
)
from app.services.tenant.schemas.create_tenant_user_role import CreateTenantUserRoleRequest


class AssignTenantUserRoles(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: AssignTenantUserRolesRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.tenant_user_role_repo = TenantUserRoleRepository(db_session=db_session)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)

    async def execute(self) -> AssignTenantUserRolesResponse:
        tenant_user = await self.tenant_user_repo.find_by_id(
            self.request_dto.tenant_user_id
        )

        if not tenant_user:
            raise AppValidationError(details={"tenant_user_id": "Tenant user not found."})

        platform_mode = self.request_dto.platform_mode

        for config in self.request_dto.role_configs:
            await self._process_role_config(tenant_user, platform_mode, config)

        return AssignTenantUserRolesResponse(tenant_user_id=tenant_user.id)

    async def _process_role_config(self, tenant_user, platform_mode: str, config):
        for oh_role_id in config.oh_role_ids:
            existing_roles = await self._get_existing_roles(tenant_user.id, platform_mode, oh_role_id)

            requested_entities = set(config.tenant_entity_ids or [])

            if (self.request_dto.action == RequestTenantUserRoleAction.CREATE.value and not requested_entities) \
                    or (self.request_dto.action == RequestTenantUserRoleAction.UPDATE.value):
                await self._deactivate_removed_roles(existing_roles, requested_entities)

            await self._create_missing_roles(tenant_user, config, requested_entities, oh_role_id)

    async def _get_existing_roles(self, tenant_user_id: int, platform_mode: str, oh_role_id: int):
        return await self.tenant_user_role_repo.find_multiples(
            {
                "tenant_user_id": tenant_user_id,
                "platform_mode": platform_mode,
                "oh_role_id": oh_role_id,
                "state": TenantUserRoleState.ACTIVE.value,
            }
        )

    async def _deactivate_removed_roles(self, existing_roles, requested_entities: set):
        for role in existing_roles:
            if role.tenant_entity_id not in requested_entities:
                await self.tenant_user_role_repo.deactivate_tenant_user_role(tenant_user_role=role)

    async def _create_missing_roles(self, tenant_user, config, requested_entities: set, oh_role_id: int):
        base_payload = {
            "tenant_user_id": tenant_user.id,
            "user_id": tenant_user.user_id,
            "platform_mode": self.request_dto.platform_mode,
            "oh_role_id": oh_role_id,
            "data_scope": config.data_scope,
        }

        if not requested_entities:
            create_dto = CreateTenantUserRoleRequest.model_validate(base_payload)
            await CreateTenantUserRole(request_dto=create_dto, db_session=self.db_session).run()
            return

        for entity_id in requested_entities:
            create_dto = CreateTenantUserRoleRequest.model_validate(
                {**base_payload, "tenant_entity_id": entity_id}
            )

            await CreateTenantUserRole(request_dto=create_dto, db_session=self.db_session).run()
