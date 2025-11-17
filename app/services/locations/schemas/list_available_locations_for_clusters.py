from pydantic import computed_field, Field
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from utility_app.services.locations.schemas.list_locations import ListLocationRead
from app.constants.enums.location_enums import CreateCluster, ClusterTypes, ClusterLocationTypes, ClusterViewMode
from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto

class DirectFilterFields(BaseSchema):
    pass

class IndirectFilterFields(BaseSchema):
    except_ids: int | list[int] | None = None
    search_query: str | None = None
    locality_id: int | None = None
    region_id: int | None = None
    sub_region_id: int | None = None
    country_id: int | None = None
    type: LocationType | list[LocationType] | None = None
    facility_type: LocationFacilityType | list[LocationFacilityType] | None = None

    
class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    id: int = Field(default=None, alias="cluster_id")
    omit_clusters: bool | None = False
class ListAvailableClusterLocationRequestDto(BaseListRequestDto):
    id: int
    sort_by: str | None = None
    sort_order: str | None = None
    filters: AllowedFilterFields | None = None
    mode: ClusterViewMode | None = ClusterViewMode.VIEW.value

class ListLocationWithMappingRead(ListLocationRead):
    location_mapping_id: int | None = None
    
class ListAvailableClusterLocationResponseDto(BaseListResponseDto):
    data: list[ListLocationWithMappingRead] | None = None
    total_selected_count: int | None = None