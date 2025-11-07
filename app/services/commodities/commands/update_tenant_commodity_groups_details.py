from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.commodity_group_repository import CommodityGroupRepository
from app.services.commodities.schemas.update_tenant_commodity_groups_details import UpdateCommodityGroupDetailRequestDto, UpdateCommodityGroupDetailResponseDto

class UpdateCommodityGroupDetails(AsyncBaseCommand):
    def __init__(self,request: Request, request_dto: UpdateCommodityGroupDetailRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.commodity_group_repo = CommodityGroupRepository(db_session)

    async def execute(self):
        
        request = self.normalise_to_list(self.request_dto)   
        location_cluster_id = self.request_dto.id
        
        location_cluster = await self.commodity_group_repo.update_commodity_group(
            location_cluster_id=location_cluster_id,dto=request
        )
        return UpdateCommodityGroupDetailResponseDto.model_validate(location_cluster)
    
    @staticmethod
    def normalise_to_list(request_dto):
        services_mapped = request_dto.services_mapped
        tags = request_dto.tags
        
        if isinstance(services_mapped,int):
            services_mapped = [services_mapped]
        
        if isinstance(tags,str):
            tags = [tags]
            
        request_dto.services_mapped = services_mapped
        request_dto.tags = tags
        
        return request_dto
        
