from starlette.requests import Request

from app.services.locations.commands.list_location_cluster_tags import ListClusterLocationTags
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.list_location_cluster_tags import (
    ListClusterLocationsTagsRequestDto,
    ListClusterLocationsTagsResponseDto,
)

router = LocationAPIRouter()

@router.post("/list_cluster_location_tags", response_model=ListClusterLocationsTagsResponseDto)
async def list_cluster_location_tags(request: Request, request_dto: ListClusterLocationsTagsRequestDto):
    db_session = request.state.db_session
    cmd = ListClusterLocationTags(request_dto=request_dto, db_session=db_session)
    return await cmd.run()