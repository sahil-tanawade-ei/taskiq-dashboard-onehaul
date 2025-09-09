from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_repository import TenantRepository
from app.services.tenant.schemas.create_tenant_schema import (
    CreateTenantRequest,
    CreateTenantResponse,
)
from app.services.tenant.schemas.tenant_schema import TenantCreate


class CreateTenant(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_repo = TenantRepository(db_session=db_session)

    async def execute(self) -> CreateTenantResponse:
        dto = TenantCreate.model_validate(self.request_dto)
        tenant = await self.tenant_repo.create_tenant(dto)
        return CreateTenantResponse.model_validate(tenant)
