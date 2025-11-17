from datetime import datetime
from pydantic import computed_field, Field
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from utility_app.services.locations.schemas.list_locations import ListLocationRead
from app.constants.enums.location_enums import CreateCluster, ClusterTypes, ClusterLocationTypes, CreateClusterMethod
from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto
from app.services.users.schemas.user_schema import UserReadSummary

class DirectFilterFields(BaseSchema):
    state: CreateCluster | list[CreateCluster] | None = None
    cluster_location_types: ClusterLocationTypes | list[ClusterLocationTypes] | None = None
    cluster_type: ClusterTypes | list[ClusterTypes] | None = None
    tags: str | list[str] | None = None
    added_by_user_id: int | None = None

class AdditionOverlap(BaseSchema):
    addition_start_date: datetime
    addition_end_date: datetime
           
class IndirectFilterFields(BaseSchema):
    except_ids: int | list[int] | None = None
    search_query: str | None = None
    addition_overlap: AdditionOverlap | None = None

class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass

class ListLocationClustersRequestDto(BaseListRequestDto):
    id: int | None = None
    filters: AllowedFilterFields | None = None

class ListLocationWithMappingRead(BaseSchema):
    id: int | None = None
    state: CreateCluster
    name: str | None = None
    cluster_location_types: ClusterLocationTypes | list[ClusterLocationTypes] | None = None
    cluster_type: ClusterTypes | None = None
    description: str | None = None
    tags: str | list[str] | None = None
    added_by_user: UserReadSummary | None = None
    created_at: datetime | None = None
    total_location_count: int | None = None 
    addition_mode: CreateClusterMethod | None = CreateClusterMethod.MANUAL.value

    
class ListLocationClustersResponseDto(BaseListResponseDto):
    data: list[ListLocationWithMappingRead] | None = None