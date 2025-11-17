from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from app.constants.enums.location_enums import CreateCluster, ClusterTypes, ClusterLocationTypes, CreateClusterMethod 
from app.extensions.base_schema import BaseSchema


class CreateLocationClusterDetailRead(BaseSchema):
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
    addition_mode: CreateClusterMethod | None = CreateClusterMethod.MANUAL 
    
class CreateLocationClusterDetailRequestDto(CreateLocationClusterDetailRead):
    pass
class CreateLocationClusterDetailResponseDto(BaseSchema):
    id: int
    name: str
    message: str | None = "Location Cluster Detail created successfully"