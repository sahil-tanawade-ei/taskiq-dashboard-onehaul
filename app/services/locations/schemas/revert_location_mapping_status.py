from app.extensions.base_schema import BaseSchema


class RevertLocationMappingRequest(BaseSchema):
    cluster_id: int | None = None
    location_mapping_id: int | None = None


class RevertLocationMappingResponse(BaseSchema):
    message: str = "Revert successful."
    location_mapping_id: int | None = None
    cluster_id: int | None = None
