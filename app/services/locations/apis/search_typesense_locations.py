from utility_app.services.locations.commands.calculate_typesense_location_score import CalculateTypesenseLocationScore
from utility_app.services.locations.commands.search_typesense_locations import SearchTypesenseLocations
from utility_app.services.locations.schemas.search_typesense_locations import SearchTypeSenseLocationsRequest, \
    SearchTypeSenseLocationsResponse

from app.services.locations.location_api_router import LocationAPIRouter

router = LocationAPIRouter()


@router.post('/search_typesense_locations', response_model=SearchTypeSenseLocationsResponse)
def search_typesense_locations(request_dto: SearchTypeSenseLocationsRequest):
    return SearchTypesenseLocations(request_dto).run()
