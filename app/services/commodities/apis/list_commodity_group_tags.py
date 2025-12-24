from starlette.requests import Request

from app.services.commodities.commands.list_commodity_group_tags import ListCommodityGroupTags
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.list_commodity_group_tags import (
    ListCommodityGroupTagsRequestDto,
    ListCommodityGroupTagsResponseDto,
)

router = CommodityApiRouter()

@router.post("/list_commodity_group_tags", response_model=ListCommodityGroupTagsResponseDto)
async def list_commodity_group_tags(request: Request, request_dto: ListCommodityGroupTagsRequestDto):
    db_session = request.state.db_session
    cmd = ListCommodityGroupTags(request_dto=request_dto, db_session=db_session)
    return await cmd.run()