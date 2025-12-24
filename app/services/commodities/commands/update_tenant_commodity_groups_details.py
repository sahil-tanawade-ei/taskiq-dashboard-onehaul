from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.commands.index_typesense_commodities import IndexTypesenseCommodities
from app.services.commodities.repositories.commodity_group_repository import (
    CommodityGroupRepository,
)
from app.services.commodities.repositories.tenant_commodity_repository import (
    TenantCommodityRepository,
)
from app.services.commodities.schemas.update_tenant_commodity_groups_details import (
    UpdateCommodityGroupDetailRequestDto,
    UpdateCommodityGroupDetailResponseDto,
)


class UpdateCommodityGroupDetails(AsyncBaseCommand):
    def __init__(self,request: Request, request_dto: UpdateCommodityGroupDetailRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.commodity_group_repo = CommodityGroupRepository(db_session)
        self.commodity_repo = TenantCommodityRepository(db_session)

    async def execute(self):
        
        request = self.normalise_to_list(self.request_dto)   
        commodity_group_id = self.request_dto.id
        
        commodity_group = await self.commodity_group_repo.update_commodity_group(
            commodity_group_id=commodity_group_id,dto=request
        )
        if commodity_group.tenant_commodity_id:
            tenant_commodity = await self.commodity_repo.find_by_id(commodity_group.tenant_commodity_id)
            tenant_commodity.tags = request.tags
            tenant_commodity.code = request.name
            tenant_commodity.description = request.description
            tenant_commodity.services_mapped = request.services_mapped
            try:
                await IndexTypesenseCommodities(db_session=self.db_session, commodity_id=tenant_commodity.id).run()
            except Exception:
                pass
        return UpdateCommodityGroupDetailResponseDto.model_validate(commodity_group)
    
    @staticmethod
    def normalise_to_list(request_dto):
        services_mapped = request_dto.services_mapped
        tags = request_dto.tags
        
        if isinstance(services_mapped,str):
            services_mapped = [services_mapped]
        
        if isinstance(tags,str):
            tags = [tags]
            
        request_dto.services_mapped = services_mapped
        request_dto.tags = tags
        
        return request_dto
        
