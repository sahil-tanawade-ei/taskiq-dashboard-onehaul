from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_repository import TenantRepository
from app.services.tenant.schemas.tenant_schema import TenantUpdate
from app.services.tenant.schemas.update_tenant_schema import (
    UpdateTenantRequest,
    UpdateTenantResponse,
)


class UpdateTenant(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_repo = TenantRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantResponse:
        dto = TenantUpdate.model_validate(self.request_dto)

        tenant = await self.tenant_repo.update_tenant(dto)

        return UpdateTenantResponse.model_validate(tenant)
