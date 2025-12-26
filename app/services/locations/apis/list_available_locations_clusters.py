from starlette.requests import Request
from utility_app.services.locations.commands.list_locations import ListLocations
from utility_app.services.locations.schemas.list_locations import (
    ListLocationsRequestDto,
)

from app.services.locations.commands.list_available_locations_for_clusters import (
    ListAvailableLocationsForClusters,
)
from app.services.locations.helper.list_location_helper import list_location_helper
from app.services.locations.helper.location_count_mapping_helper import (
    location_count_mapping_helper,
)
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.list_available_locations_for_clusters import (
    ListAvailableClusterLocationRequestDto,
    ListAvailableClusterLocationResponseDto,
)

router = LocationAPIRouter()


@router.post("/list_available_locations_clusters", response_model=ListAvailableClusterLocationResponseDto)
async def list_available_locations_for_clusters(request: Request, request_dto: ListAvailableClusterLocationRequestDto):
    db_session = request.state.db_session
    cluster_id = request_dto.id
    mode = request_dto.mode
    cluster_filter = request_dto.filters and request_dto.filters.id
    if cluster_filter:
        locations = await ListAvailableLocationsForClusters(request_dto, db_session).run()
    else:
        request_dto = ListLocationsRequestDto.model_validate(request_dto.model_dump())
        request_dto = list_location_helper(request_dto)
        locations = await ListLocations(request_dto).run()

    locations = await location_count_mapping_helper(cluster_id, locations, mode, db_session, cluster_filter,request_dto.filters)
    return ListAvailableClusterLocationResponseDto.model_validate(locations)
