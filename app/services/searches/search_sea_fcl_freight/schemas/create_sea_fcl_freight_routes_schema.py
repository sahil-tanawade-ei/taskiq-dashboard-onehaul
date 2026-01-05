from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_routes_schema import (
    SearchSeaFclFreightRoutesCreate,
    SearchSeaFclFreightRoutesRead,
)


class CreateSeaFclFreightRoutesRequest(SearchSeaFclFreightRoutesCreate):
    pass


class CreateSeaFclFreightRoutesResponse(SearchSeaFclFreightRoutesRead):
    pass
