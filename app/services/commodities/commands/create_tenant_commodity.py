from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.tenant_commodity_repository import (
    TenantCommodityRepository,
)
from app.services.commodities.schemas.create_tenant_commodity import (
    CreateTenantCommodityRequest,
    CreateTenantCommodityResponse,
)
from app.services.commodities.schemas.tenant_commodities import TenantCommodityCreate


class CreateTenantCommodity(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantCommodityRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_commodity_repo = TenantCommodityRepository(db_session=db_session)

    async def execute(self) -> CreateTenantCommodityResponse:
        tenant_commodity_create_dto = TenantCommodityCreate.model_validate(
            self.request_dto.to_dict()
        )

        tenant_commodity = await self.tenant_commodity_repo.create_tenant_commodity(
            dto=tenant_commodity_create_dto
        )

        return CreateTenantCommodityResponse.model_validate(tenant_commodity)
