from app.services.locations.schemas.location_cluster_session import (
    ClusterLocationSessionCreate,
    ClusterLocationSessionRead,
)


class CreateClusterLocationSessionRequest(ClusterLocationSessionCreate):
    pass


class CreateClusterLocationSessionResponse(ClusterLocationSessionRead):
    pass
