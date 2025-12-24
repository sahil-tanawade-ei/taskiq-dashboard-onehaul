from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_routes_schema import (
    SearchSeaFclFreightRoutesSummary,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_service_schema import (
    SearchSeaFclFreightServiceSummary,
)


class DirectFilterFields(BaseSchema):
    search_id: int


class IndirectFilterFields(BaseSchema):
    pass


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListRateCardsRequest(BaseListRequestDto):
    filters: AllFilterFields | None = None


class ListRateCardsResponseObject(BaseSchema):
    # support multiple routes per rate card
    route_data: list[SearchSeaFclFreightRoutesSummary] = []
    services_data: list[SearchSeaFclFreightServiceSummary] = []


class ListRateCardsResponse(BaseListResponseDto):
    data: list = [ListRateCardsResponseObject]
