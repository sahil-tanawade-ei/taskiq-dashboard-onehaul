from utility_app.services.commodities.commands.list_commodities import ListCommodities
from utility_app.services.commodities.schemas.list_commodities import ListCommoditiesResponseDto, \
    ListCommoditiesRequestDto

from app.services.commodities.commodity_api_router import CommodityAPIRouter

router = CommodityAPIRouter()


@router.post("/list_commodities", response_model=ListCommoditiesResponseDto)
async def list_commodities(request_dto: ListCommoditiesRequestDto):
    return await ListCommodities(request_dto).run()
