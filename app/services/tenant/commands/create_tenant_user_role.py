from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.auth.commands.get_resource_role_permissions import GetResourceRolePermissions
from app.services.tenant.repositories.tenant_user_role_repository import TenantUserRoleRepository
from app.services.tenant.schemas.create_tenant_user_role import CreateTenantUserRoleRequest, \
    CreateTenantUserRoleResponse
from app.services.tenant.schemas.tenant_user_role import TenantUserRoleCreate


class CreateTenantUserRole(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CreateTenantUserRoleRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.tenant_user_role_repo = TenantUserRoleRepository(db_session=db_session)

    async def execute(self) -> CreateTenantUserRoleResponse:
        role_data_scopes = await self._get_role_data_scope()
        import ipdb; ipdb.set_trace()

        if self.request_dto.data_scope not in role_data_scopes:
            raise AppValidationError(
                details={
                    "data_scope": (
                        f"Invalid data scope provided. "
                        f"Allowed data scopes are: {role_data_scopes}")
                }
            )

        create_dto = TenantUserRoleCreate.model_validate(self.request_dto)

        tenant_user_role = await self.tenant_user_role_repo.create(create_dto=create_dto)

        return CreateTenantUserRoleResponse.model_validate(tenant_user_role)

    async def _get_role_data_scope(self):
        role_data = await GetResourceRolePermissions(
            db_session=self.db_session, request_dto={"role_id": self.request_dto.oh_role_id}
        ).run()

        return role_data["role_detail"].get("data_scopes")
