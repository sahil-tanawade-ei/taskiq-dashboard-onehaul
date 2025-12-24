from starlette.requests import Request

from app.services.commodities.commands.list_tenant_commodity_group_mapping import (
    ListTenantCommodityGroupMapping,
)
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.list_tenant_commodity_group_mapping import (
    ListTenantCommodityGroupMappingsRequestDto,
    ListTenantCommodityGroupMappingsResponseDto,
)

router = CommodityApiRouter()


@router.post("/list_tenant_commodity_group_mapping", response_model=ListTenantCommodityGroupMappingsResponseDto)
async def list_tenant_commodity_group_mapping(request: Request, request_dto: ListTenantCommodityGroupMappingsRequestDto):
    db_session = request.state.db_session
    locations = await ListTenantCommodityGroupMapping(request=request, request_dto=request_dto, db_session=db_session).run()
    return ListTenantCommodityGroupMappingsResponseDto.model_validate(locations)
