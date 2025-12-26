from starlette.requests import Request

from app.services.locations.commands.list_cluster_locations import ListClusterLocations
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.list_cluster_locations import (
    ListClusterLocationsRequestDto,
    ListClusterLocationsResponseDto,
)

router = LocationAPIRouter()


@router.post("/list_cluster_locations", response_model=ListClusterLocationsResponseDto)
async def list_cluster_locations(request: Request, request_dto: ListClusterLocationsRequestDto):
    db_session = request.state.db_session
    locations = await ListClusterLocations(request_dto, db_session).run()
    return ListClusterLocationsResponseDto.model_validate(locations)
