from app.extensions.base_schema import BaseSchema


class DeactivateClusterLocationRequest(BaseSchema):
    location_mapping_id: int | list[int]


class DeactivateClusterLocationResponse(BaseSchema):
    message: str = "Cluster location deleted successfully."
    location_mapping_id: int | list[int]
