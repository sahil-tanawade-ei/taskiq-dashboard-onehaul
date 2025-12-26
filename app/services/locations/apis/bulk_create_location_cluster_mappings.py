from starlette.requests import Request

from app.constants.enums.location_enums import (
    ClusterMappingSessionState,
    ClusterMappingSessionType,
)
from app.db.transaction import transaction
from app.services.locations.commands.bulk_create_location_cluster_mappings import (
    BulkCreateClusterLocationMappings,
)
from app.services.locations.commands.get_current_cluster_mapping_session import (
    GetCurrentClusterLocationSession,
)
from app.services.locations.commands.update_location_cluster_session import (
    UpdateLocationClusterSession,
)
from app.services.locations.helper.create_location_cluster_session_helper import (
    _create_location_cluster_session,
)
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.bulk_create_location_cluster_mappings import (
    BulkCreateClusterMappingResponseDto,
    BulkCreateLocationMappingRequestDto,
)
from app.services.locations.schemas.get_current_location_cluster_mapping_session import (
    GetCurrentClusterLocationSessionRequest,
)
from app.services.locations.schemas.update_location_cluster_session import (
    UpdateClusterLocationSessionRequest,
)

router = LocationAPIRouter()


@router.post("/bulk_create_location_cluster_mappings", response_model=BulkCreateClusterMappingResponseDto)
async def bulk_create_location_cluster_mappings(request: Request, request_dto: BulkCreateLocationMappingRequestDto):
    db_session = request.state.db_session

    async with transaction(session=db_session):
        get_request_dto = GetCurrentClusterLocationSessionRequest.model_validate(request_dto)
        get_request_dto.session_type = ClusterMappingSessionType.VALIDATION

        current_cluster_location_session = await GetCurrentClusterLocationSession(
            db_session=db_session, request_dto=get_request_dto
        ).run()

        update_dto = UpdateClusterLocationSessionRequest.model_validate(
            {
                "id": current_cluster_location_session.id,
                "state": ClusterMappingSessionState.ACTIVE,
                "content": {"data": {"url": request_dto.csv_url}},
            }
        )

        await UpdateLocationClusterSession(db_session=db_session, request_dto=update_dto).run()

        cluster_location_session = await _create_location_cluster_session(db_session=db_session, cluster_id=request_dto.cluster_id, session_type=ClusterMappingSessionType.CREATION, session_state=ClusterMappingSessionState.IN_PROGRESS)

        request_dto.cluster_session_id = cluster_location_session.id
        
        BulkCreateClusterLocationMappings.delay(request_data=request_dto.to_dict())

        return BulkCreateClusterMappingResponseDto.model_validate(request_dto)
