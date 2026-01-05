from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_service_schema import (
    SearchSeaFclFreightServiceRead,
    SearchSeaFclFreightServiceUpdate,
)


class UpdateSearchSeaFclFreightServiceRequest(SearchSeaFclFreightServiceUpdate):
    pass


class UpdateSearchSeaFclFreightServiceResponse(SearchSeaFclFreightServiceRead):
    pass

