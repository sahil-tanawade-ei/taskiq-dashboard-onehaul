from starlette.requests import Request

from app.services.commodities.commands.list_commodity_groups import (
    ListCommodityGroups,
)
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.list_commodity_groups import (
    ListCommodityGroupsRequestDto,
    ListCommodityGroupsResponseDto,
)

router = CommodityApiRouter()


@router.post("/list_commodity_groups", response_model=ListCommodityGroupsResponseDto)
async def list_commodity_groups(request: Request, request_dto: ListCommodityGroupsRequestDto):
    db_session = request.state.db_session

    command = ListCommodityGroups(request= request,request_dto=request_dto, db_session=db_session)
    return await command.run()
