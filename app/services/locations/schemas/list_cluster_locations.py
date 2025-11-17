from pydantic import computed_field, Field
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from utility_app.services.locations.schemas.list_locations import ListLocationRead, LocationRead
from app.constants.enums.location_enums import CreateCluster, ClusterTypes, ClusterLocationTypes, ClusterViewMode, CreateClusterMethod
from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto

class DirectFilterFields(BaseSchema):
    cluster_location_types: ClusterLocationTypes | list[ClusterLocationTypes] | None = None

class IndirectFilterFields(BaseSchema):
    except_ids: int | list[int] | None = None
    search_query: str | None = None
    locality_id: int | None = None
    region_id: int | None = None
    sub_region_id: int | None = None
    country_id: int | None = None
    cluster_id: int | None = None

class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass
class ListClusterLocationsRequestDto(BaseListRequestDto):
    id: int
    filters: AllowedFilterFields | None = None
    mode: ClusterViewMode | None = ClusterViewMode.VIEW.value

class DownloadListLocationRead(ListLocationRead):
    region: LocationRead | None = Field(default=None)
    sub_region: LocationRead | None = Field(default=None)
    country: LocationRead | None = Field(default=None)
    location_mapping_id: int | None = None
    state: CreateCluster | None = None
    edit_state: CreateCluster | None = None
    
class DownloadListClusterLocationsResponseDto(BaseListResponseDto):
    data: list[DownloadListLocationRead] | None = None
    
class ListLocationWithMappingRead(ListLocationRead):
    location_mapping_id: int | None = None
    state: CreateCluster | None = None
    edit_state: CreateCluster | None = None
    
class ListClusterLocationsResponseDto(BaseListResponseDto):
    data: list[ListLocationWithMappingRead] | None = None