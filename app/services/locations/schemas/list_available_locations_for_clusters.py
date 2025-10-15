from pydantic import computed_field, Field
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from utility_app.services.locations.schemas.list_locations import ListLocationRead
from app.constants.enums.location_enums import CreateCluster, ClusterTypes, ClusterLocationTypes
from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto

class DirectFilterFields(BaseSchema):
    id: int = Field(default=None, alias="cluster_id")
    region_id: int | None = None
    country_id: int | None = None

class IndirectFilterFields(BaseSchema):
    exclude_ids: int | list[int] | None = None
    search_query: str | None = None

    
class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass
class ListAvailableClusterLocationRequestDto(BaseListRequestDto):
    id: int
    filters: AllowedFilterFields | None = None

class ListLocationWithMappingRead(ListLocationRead):
    location_mapping_id: int | None = None
    
class ListAvailableClusterLocationResponseDto(BaseListResponseDto):
    data: list[ListLocationWithMappingRead] | None = None