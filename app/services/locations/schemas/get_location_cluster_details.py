
from app.constants.enums.location_enums import (
    ClusterLocationTypes,
    ClusterTypes,
    ClusterViewMode,
    CreateCluster,
)
from app.extensions.base_schema import BaseSchema


class GetLocationClusterDetailsRequest(BaseSchema):
    id: int
    mode: ClusterViewMode | None = ClusterViewMode.VIEW.value

class GetLocationClusterDetailsResponse(BaseSchema):
    id: int
    name: str
    tenant_location_id: int | None = None
    cluster_location_types: ClusterLocationTypes | list[ClusterLocationTypes] | None = None
    cluster_type: ClusterTypes | None = None
    description: str | None = None
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    tags: list[str] | None = None
    added_by_user_id: int | None = None
    state: CreateCluster | None = None
    added_draft: int | None = None
    deleted_draft: int | None = None
    total_draft: int | None = None
