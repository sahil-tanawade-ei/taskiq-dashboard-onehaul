from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request
from sqlalchemy import select, func
from app.extensions.base_command import AsyncBaseCommand
from app.constants.enums.commodity_enums import TenantCommodityGroupsState
from app.services.commodities.models.tenant_commodity_groups import TenantCommodityGroups
from app.services.commodities.repositories.commodity_group_repository import CommodityGroupRepository
from app.services.commodities.schemas.create_tenant_commodity_groups_details import CreateCommodityGroupDetailRequestDto, CreateCommodityGroupDetailResponseDto, CreateCommodityGroupDetailRead
from app.core.error_handler import (
    AppValidationError,
)

class CreateCommodityGroupDetails(AsyncBaseCommand):
    def __init__(self,request: Request, request_dto: CreateCommodityGroupDetailRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.commodity_group_repo = CommodityGroupRepository(db_session)

    async def execute(self):
        
        request = self.normalise_to_list(self.request_dto)   
                     
        commodity_group_request_dto = CreateCommodityGroupDetailRead.model_validate(
            {
                **request.to_dict(),
                "state": TenantCommodityGroupsState.DRAFT
            }
        )

        result = await self.commodity_group_repo.duplicate_name_check(dto=commodity_group_request_dto)
        if result:
            raise AppValidationError(
                message = "Group name already exists", 
                details = {"name": "Group name already exists"}
            )

        location_cluster = await self.commodity_group_repo.create_commodity_group(
            commodity_group_request_dto
        )

        return CreateCommodityGroupDetailResponseDto.model_validate(location_cluster)
    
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
        
