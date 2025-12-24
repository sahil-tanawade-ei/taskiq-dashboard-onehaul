from starlette.requests import Request
from utility_app.services.locations.commands.list_locations import ListLocations
from utility_app.services.locations.schemas.list_locations import (
    AllowedFilterFields,
    ListLocationsRequestDto,
    ListLocationsResponseDto,
)

from app.constants.enums.global_enums import PlatformModes
from app.services.locations.helper.list_location_helper import list_location_helper
from app.services.locations.location_api_router import LocationAPIRouter

router = LocationAPIRouter()
from loguru import logger


@router.post("/list_locations", response_model=ListLocationsResponseDto)
async def list_locations(request: Request, request_dto: ListLocationsRequestDto):
    filters = request_dto.filters or AllowedFilterFields()

    if request.state.platform_mode == PlatformModes.LOGISTICS.value:
        filters.tenant_entity_ids = [int(request.state.current_tenant_entity_id)]

    request_dto = list_location_helper(request_dto)

    logger.info("POST /list_locations request_dto: {}", request_dto)

    return await ListLocations(request_dto).run()
