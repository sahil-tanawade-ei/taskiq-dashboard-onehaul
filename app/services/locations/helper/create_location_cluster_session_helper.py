from sqlalchemy.ext.asyncio import AsyncSession
from app.services.locations.schemas.create_location_cluster_session import (
    CreateClusterLocationSessionRequest,
    CreateClusterLocationSessionResponse,
)

from app.services.locations.commands.create_location_cluster_session import (
    CreateClusterLocationSession,
)

from app.constants.enums.location_enums import (
    ClusterMappingSessionState,
    ClusterMappingSessionType,
)


async def _create_location_cluster_session(
    db_session: AsyncSession,
    cluster_id: int,
    session_type: ClusterMappingSessionType,
    session_state: ClusterMappingSessionState,
) -> CreateClusterLocationSessionResponse:
    create_dto = CreateClusterLocationSessionRequest.model_validate(
        {
            "cluster_id": cluster_id,
            "session_type": session_type,
            "data_format": "csv",
            "content": {"data": None},
            "state": session_state,
        }
    )
    return await CreateClusterLocationSession(db_session=db_session, request_dto=create_dto).run()
