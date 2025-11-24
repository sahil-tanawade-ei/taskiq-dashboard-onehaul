from starlette.requests import Request
from fastapi import Query
from app.services.commodities.schemas.get_commodity_group_details import (
    GetCommodityGroupDetailsRequest,
    GetCommodityGroupDetailsResponse,
)
from app.services.commodities.commands.get_commodity_group_details import GetCommodityGroupDetails
from app.services.commodities.commodity_api_router import CommodityApiRouter

router = CommodityApiRouter()

@router.get("/get_commodity_group_details", response_model=GetCommodityGroupDetailsResponse)
async def get_commodity_group_details(request: Request, commodity_group_id: int | None = Query(default=None), tenant_commodity_id: int | None = Query(default=None)):
    request_dto = GetCommodityGroupDetailsRequest(id=commodity_group_id, tenant_commodity_id=tenant_commodity_id)
    command = GetCommodityGroupDetails(request=request,request_dto=request_dto, db_session=request.state.db_session)

    return await command.execute()
