from app.constants.enums.location_enums import ClusterMappingSessionState, ClusterMappingSessionType
from app.extensions.base_schema import BaseSchema
from app.services.locations.schemas.location_cluster_session import ClusterLocationSessionRead


class GetCurrentClusterLocationSessionRequest(BaseSchema):
    cluster_id: int
    session_type: ClusterMappingSessionType | None = None
    state: ClusterMappingSessionState | None = None


class GetCurrentClusterLocationSessionResponse(ClusterLocationSessionRead):
    pass
