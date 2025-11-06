from app.extensions.base_schema import BaseSchema


class DownloadClusterLocationsTemplateRequestDTO(BaseSchema):
    cluster_id: int
