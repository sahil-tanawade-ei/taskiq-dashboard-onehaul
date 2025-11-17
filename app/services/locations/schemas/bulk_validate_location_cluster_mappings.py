from app.extensions.base_schema import BaseSchema


class BaseBulkValidateLocationMapping(BaseSchema):
    cluster_id: int
    csv_url: str


class BulkValidateLocationMappingRequest(BaseBulkValidateLocationMapping):
    cluster_session_id: int | None = None


class BulkValidateLocationMappingResponse(BaseSchema):
    cluster_id: int
    cluster_session_id: int
    csv_url: str
