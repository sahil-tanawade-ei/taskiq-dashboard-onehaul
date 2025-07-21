from utility_app.services.locations.commands.list_locations import ListLocations
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.list_locations import ListLocationsResponseDto, ListLocationsRequestDto

router = LocationAPIRouter()


@router.post("/list_locations", response_model=ListLocationsResponseDto)
async def list_tenant_entities(request_dto: ListLocationsRequestDto):
    return await ListLocations(request_dto).run()
