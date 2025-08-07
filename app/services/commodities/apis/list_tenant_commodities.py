from starlette.requests import Request

from app.services.commodities.commands.list_tenant_commodities import ListTenantCommodities
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.list_tenant_commodities import (
    ListTenantCommoditiesRequestDto,
    ListTenantCommoditiesResponseDto,
)

router = CommodityApiRouter()


@router.post('/list_tenant_commodities', response_model=ListTenantCommoditiesResponseDto)
async def list_tenant_charge_codes(request: Request, request_dto: ListTenantCommoditiesRequestDto):
    return await ListTenantCommodities(request_dto=request_dto, db_session=request.state.db_session).run()
