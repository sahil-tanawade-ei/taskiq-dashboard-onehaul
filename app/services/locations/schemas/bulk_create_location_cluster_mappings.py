from app.extensions.base_schema import BaseSchema


class BaseBulkCreateLocationMapping(BaseSchema):
    cluster_id: int
    csv_url: str


class BulkCreateLocationMappingRequestDto(BaseBulkCreateLocationMapping):
    cluster_session_id: int | None = None


class BulkCreateClusterMappingResponseDto(BaseSchema):
    cluster_id: int
    cluster_session_id: int
    csv_url: str
