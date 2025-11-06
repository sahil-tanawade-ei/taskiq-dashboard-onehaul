from app.services.locations.schemas.location_cluster_session import (
    ClusterLocationSessionRead,
    ClusterLocationSessionUpdate,
)


class UpdateClusterLocationSessionRequest(ClusterLocationSessionUpdate):
    id: int


class UpdateClusterLocationSessionResponse(ClusterLocationSessionRead):
    pass
