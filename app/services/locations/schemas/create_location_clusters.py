from pydantic import Field

from app.extensions.base_schema import BaseSchema


class CreateClusterTenantLocationRequestDto(BaseSchema):
    cluster_id: int = Field(..., alias="object_id")

class CreateClusterTenantLocationResponseDto(BaseSchema):
    cluster_id: int
    tenant_location_id: int
    message: str | None = None