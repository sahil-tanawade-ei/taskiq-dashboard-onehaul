from utility_app.services.commodities.commands.search_typesense_commodities import (
    SearchTypesenseCommodities,
)
from utility_app.services.commodities.schemas.search_typesense_commodities import (
    SearchTypeSenseCommoditiesRequest,
    SearchTypeSenseCommoditiesResponse,
)

from app.services.commodities.commodity_api_router import CommodityApiRouter

router = CommodityApiRouter()

@router.post('/search_typesense_commodities', response_model=SearchTypeSenseCommoditiesResponse)
def search_typesense_commodities(request_dto: SearchTypeSenseCommoditiesRequest):
    return SearchTypesenseCommodities(request_dto).run()
