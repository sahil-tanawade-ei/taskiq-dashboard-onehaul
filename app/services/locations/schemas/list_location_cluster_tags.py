from pydantic import computed_field, Field
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from utility_app.services.locations.schemas.list_locations import ListLocationRead
from app.constants.enums.location_enums import CreateCluster, ClusterTypes, ClusterLocationTypes
from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto

class DirectFilterFields(BaseSchema):
    pass

class IndirectFilterFields(BaseSchema):
    search_query: str | None = None

class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass
class ListClusterLocationsTagsRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None

class ListLocationWithMappingRead(BaseSchema):
    tag: str | None = None
    
class ListClusterLocationsTagsResponseDto(BaseListResponseDto):
    data: list[ListLocationWithMappingRead] | None = None