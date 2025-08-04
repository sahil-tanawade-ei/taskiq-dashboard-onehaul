from utility_app.services.locations.commands.list_locations import ListLocations
from utility_app.services.locations.schemas.list_locations import (
    ListLocationsRequestDto,
    ListLocationsResponseDto,
)

from app.services.locations.location_api_router import LocationAPIRouter

router = LocationAPIRouter()


@router.post("/list_locations", response_model=ListLocationsResponseDto)
async def list_locations(request_dto: ListLocationsRequestDto):
    return await ListLocations(request_dto).run()
