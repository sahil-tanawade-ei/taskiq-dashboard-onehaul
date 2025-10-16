from pydantic import BaseModel, Field

class CreateClusterTenantLocationRequestDto(BaseModel):
    cluster_id: int = Field(..., alias="object_id")

class CreateClusterTenantLocationResponseDto(BaseModel):
    cluster_id: int
    tenant_location_id: int
    message: str | None = None