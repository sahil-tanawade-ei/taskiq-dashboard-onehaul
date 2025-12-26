from datetime import datetime

from utility_app.constants.enums.commodity_enums import CommodityGroupServicesMapped

from app.constants.enums.commodity_enums import TenantCommodityGroupsState
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.users.schemas.user_schema import UserReadSummary


class DirectFilterFields(BaseSchema):
    state: TenantCommodityGroupsState | list[TenantCommodityGroupsState] | None = None
    services_mapped: CommodityGroupServicesMapped | list[CommodityGroupServicesMapped] | None = None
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

class ListCommodityGroupsRequestDto(BaseListRequestDto):
    id: int | None = None
    filters: AllowedFilterFields | None = None

class ListCommodityGroupsRead(BaseSchema):
    id: int | None = None
    services_mapped: CommodityGroupServicesMapped | list[CommodityGroupServicesMapped] | None = None
    name: str | None = None
    state: TenantCommodityGroupsState | None = None
    description: str | None = None
    tags: str | list[str] | None = None
    added_by_user: UserReadSummary | None = None
    created_at: datetime | None = None
    total_hs_codes: int | None = None 
    
class ListCommodityGroupsResponseDto(BaseListResponseDto):
    data: list[ListCommodityGroupsRead] | None = None