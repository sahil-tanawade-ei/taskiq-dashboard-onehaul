from starlette.requests import Request

from app.services.locations.commands.create_location_cluster_mapping import (
    CreateLocationClusterMappings,
)
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.create_location_clusters_mappings import (
    CreateLocationClusterMappingRequestDto,
    CreateLocationClusterMappingResponseDto,
)

from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.helper.create_location_cluster_session_helper import _create_location_cluster_session
from app.constants.enums.location_enums import (
    ClusterMappingSessionState, ClusterMappingSessionType, ClusterMappingSessionDataFormat
)
router = LocationAPIRouter()

@router.post("/create_location_cluster_mappings", response_model=CreateLocationClusterMappingResponseDto)
async def create_location_cluster_mappings(request: Request, request_dto: CreateLocationClusterMappingRequestDto):
    db_session = request.state.db_session
    cluster_location_session = await _create_location_cluster_session(db_session=db_session, cluster_id=request_dto.id, session_type=ClusterMappingSessionType.CREATION, session_state=ClusterMappingSessionState.IN_PROGRESS, data_format= ClusterMappingSessionDataFormat.MANUAL.value)
    cluster_location_session_id = cluster_location_session.id
    request_dto.session_id = cluster_location_session_id
    # command = await CreateLocationClusterMappings(request_dto=request_dto, db_session=db_session).run()
    CreateLocationClusterMappings.delay(request_data=request_dto.to_dict())

    return CreateLocationClusterMappingResponseDto.model_validate({
                "id":request_dto.id,
                "name":"Task scheduled"
            })