from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType

from app.constants.enums.location_enums import CreateCluster
from app.extensions.base_schema import BaseSchema

from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType

class DirectFilterFields(BaseSchema):
    pass
    
class IndirectFilterFields(BaseSchema):
    cluster_id: int | list[int] | None = None
    search_query: str | None = None
    except_ids: int | list[int] | None = None
    region_id: int | list[int] | None = None
    locality_id: int | list[int] | None = None
    sub_region_id: int | list[int] | None = None
    region_id: int | list[int] | None = None
    country_id: int | list[int] | None = None
    type: LocationType | list[LocationType] | None = None
    facility_type: LocationFacilityType | list[LocationFacilityType] | None = None

class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass

class CreateLocationClusterMappingRequestDto(BaseSchema):
    id: int
    location_ids: list[int] | None = None
    state: CreateCluster | None = None
    filters: AllowedFilterFields | None = None
    session_id: int | None = None
    # addition_mode: CreateClusterMethod | None = CreateClusterMethod.MANUAL
    
class CreateLocationClusterMappingResponseDto(BaseSchema):
    id: int
    name: str
    message: str | None = "Location Cluster Detail created successfully"