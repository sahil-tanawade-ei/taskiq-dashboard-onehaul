from utility_app.services.locations.commands.list_locations import ListLocations
from utility_app.services.locations.schemas.list_locations import (
    ListLocationsRequestDto,
    ListLocationsResponseDto
)

from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.helper.list_location_helper import list_location_helper

router = LocationAPIRouter()
from loguru import logger


@router.post("/list_locations", response_model=ListLocationsResponseDto)
async def list_locations(request_dto: ListLocationsRequestDto):
    request_dto = list_location_helper(request_dto)

    logger.info("POST /list_locations request_dto: {}", request_dto)

    return await ListLocations(request_dto).run()