from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_product_unit_repository import TenantProductUnitsRepository
from app.services.tenant.schemas.create_tenant_product_units_schema import (
    CreateTenantProductUnitsRequest,
    CreateTenantProductUnitsResponse,
)
from app.services.tenant.schemas.tenant_product_units_schema import TenantProductUnitsCreate


class CreateTenantProductUnits(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantProductUnitsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_product_units_repo = TenantProductUnitsRepository(db_session=db_session)

    async def execute(self) -> CreateTenantProductUnitsResponse:
        create_dto = TenantProductUnitsCreate.model_validate(self.request_dto)
        tenant_product_units = await self.tenant_product_units_repo.create_units(create_dto=create_dto)
        return CreateTenantProductUnitsResponse.model_validate(tenant_product_units)
