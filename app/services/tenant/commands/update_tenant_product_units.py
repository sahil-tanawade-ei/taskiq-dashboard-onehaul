from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_product_unit_repository import (
    TenantProductUnitsRepository,
)
from app.services.tenant.schemas.tenant_product_units_schema import TenantProductUnitsUpdate
from app.services.tenant.schemas.update_tenant_product_units_schema import (
    UpdateTenantProductUnitsRequest,
    UpdateTenantProductUnitsResponse,
)


class UpdateTenantProductUnits(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantProductUnitsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_product_units_repo = TenantProductUnitsRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantProductUnitsResponse:
        update_dto = TenantProductUnitsUpdate.model_validate(self.request_dto)
        tenant_product_units = await self.tenant_product_units_repo.update_units(update_dto=update_dto)
        await self.db_session.commit()
        return UpdateTenantProductUnitsResponse.model_validate(tenant_product_units)
