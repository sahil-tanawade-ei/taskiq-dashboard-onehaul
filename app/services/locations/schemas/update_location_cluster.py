from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from app.constants.enums.location_enums import CreateCluster, ClusterTypes, ClusterLocationTypes
from app.extensions.base_schema import BaseSchema


class UpdateLocationClusterDetailRequestDto(BaseSchema):
    name: str
    id: int | None = None
    tenant_location_id: int | None = None
    cluster_location_types: ClusterLocationTypes | list[ClusterLocationTypes] | None = None
    cluster_type: ClusterTypes | None = None
    description: str | None = None
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    tags: str | list[str] | None = None
    added_by_user_id: int | None = None
    state: str = CreateCluster.DRAFT

class UpdateLocationClusterDetailResponseDto(BaseSchema):
    id: int
    name: str
    message: str | None = "Location Cluster Detail modified successfully"