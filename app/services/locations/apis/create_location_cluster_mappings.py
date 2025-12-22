from starlette.requests import Request

from app.services.locations.commands.create_location_cluster_mapping import (
    CreateLocationClusterMappings,
)
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.create_location_clusters_mappings import (
    CreateLocationClusterMappingRequestDto,
    CreateLocationClusterMappingResponseDto,
)

router = LocationAPIRouter()

@router.post("/create_location_cluster_mappings", response_model=CreateLocationClusterMappingResponseDto)
async def create_location_cluster_mappings(request: Request, request_dto: CreateLocationClusterMappingRequestDto):
    db_session = request.state.db_session
    command = CreateLocationClusterMappings(request_dto=request_dto, db_session=db_session)
    return await command.run()