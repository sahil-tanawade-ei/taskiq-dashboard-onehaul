from starlette.requests import Request

from app.services.commodities.commands.list_tenant_commodity_group_mapping_edit import (
    ListTenantCommodityGroupEditMapping,
)
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.list_tenant_commodity_group_mapping_edit import (
    ListTenantCommodityGroupMappingsEditRequestDto,
    ListTenantCommodityGroupMappingsEditResponseDto,
)

router = CommodityApiRouter()


@router.post("/list_tenant_commodity_group_mapping_edit", response_model=ListTenantCommodityGroupMappingsEditResponseDto)
async def list_tenant_commodity_group_mapping_edit(request: Request, request_dto: ListTenantCommodityGroupMappingsEditRequestDto):
    db_session = request.state.db_session
    locations = await ListTenantCommodityGroupEditMapping(request=request, request_dto=request_dto, db_session=db_session).run()
    return ListTenantCommodityGroupMappingsEditResponseDto.model_validate(locations)
