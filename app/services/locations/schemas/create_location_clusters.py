from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from app.constants.enums.location_enums import CreateCluster, ClusterTypes, ClusterLocationTypes
from app.extensions.base_schema import BaseSchema

class DirectFilterFields(BaseSchema):
    reqion_ids: int | list[int] | None = None
    country_ids: int | list[int] | None = None
    
class IndirectFilterFields(BaseSchema):
    cluster_ids: int | list[int] | None = None
    exclude_ids: int | list[int] | None = None

class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass

class CreateLocationClusterDetailRequestDto(BaseSchema):
    id: int | list[int] | None = None
    filters: list[AllowedFilterFields] | None = None
    
class CreateLocationClusterDetailResponseDto(BaseSchema):
    id: int
    name: str
    message: str | None = "Location Cluster Detail created successfully"