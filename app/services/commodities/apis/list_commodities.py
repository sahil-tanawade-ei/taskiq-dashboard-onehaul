from utility_app.services.commodities.commands.list_commodities import ListCommodities
from utility_app.services.commodities.schemas.list_commodities import (
    ListCommoditiesRequestDto,
    ListCommoditiesResponseDto,
)

from app.services.commodities.commodity_api_router import CommodityApiRouter

router = CommodityApiRouter()


@router.post("/list_commodities", response_model=ListCommoditiesResponseDto)
async def list_commodities(request_dto: ListCommoditiesRequestDto):
    return await ListCommodities(request_dto).run()
