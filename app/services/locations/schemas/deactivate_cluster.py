from app.extensions.base_schema import BaseSchema


class DeactivateClusterRequest(BaseSchema):
    cluster_id: int


class DeactivateClusterResponse(BaseSchema):
    message: str = "Cluster deleted successfully."
    cluster_id: int
