from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.tenant_commodity_mapping_repository import (
    TenantCommodityMappingRepository,
)
from app.services.commodities.schemas.create_tenant_commodity_mapping import (
    CreateTenantCommodityMappingRequest,
    CreateTenantCommodityMappingResponse,
)
from app.services.commodities.schemas.tenant_commodity_mapping_schema import (
    TenantCommodityMappingCreate,
)


class CreateTenantCommodityMapping(AsyncBaseCommand):
    def __init__(
        self, request_dto: CreateTenantCommodityMappingRequest, db_session: AsyncSession
    ):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_commodity_mapping_repo = TenantCommodityMappingRepository(
            db_session=db_session
        )

    async def execute(self) -> CreateTenantCommodityMappingResponse:
        tenant_commodity_mapping_create_dto = TenantCommodityMappingCreate.model_validate(
            self.request_dto.to_dict()
        )

        tenant_commodity_mapping = await self.tenant_commodity_mapping_repo.create_tenant_commodity_mapping(
            dto=tenant_commodity_mapping_create_dto
        )

        return CreateTenantCommodityMappingResponse.model_validate(
            tenant_commodity_mapping
        )

