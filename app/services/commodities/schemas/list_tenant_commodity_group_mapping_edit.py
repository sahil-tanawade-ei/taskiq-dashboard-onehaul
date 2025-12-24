from typing import Literal

from utility_app.constants.enums.commodity_enums import CommodityLevelMappings

from app.constants.enums.commodity_enums import TenantCommodityMappingSelectionState
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    chapter: str | None = None
    heading: str | None = None
    sub_heading: str | None = None
    utility_commodity_id: int | list[int] | None = None
    section: str | None = None
    level: int | None = None

_allowed_group_types = [e.name.lower() for e in CommodityLevelMappings]
AllowedGroupTypes = Literal[tuple(_allowed_group_types)]

class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    chapter_not_null: bool | None = None
    heading_not_null: bool | None = None
    sub_heading_not_null: bool | None = None
    group_type: AllowedGroupTypes | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass

class ListTenantCommodityGroupMappingsEditRead(TenantCommodityRead):
    display_state: TenantCommodityMappingSelectionState | None = None

# ========= DTOs =========
class ListTenantCommodityGroupMappingsEditRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None
    sort_by: str | None = None
    sort_order: str | None = None
    id: int


class ListTenantCommodityGroupMappingsEditResponseDto(BaseListResponseDto):
    data: list[ListTenantCommodityGroupMappingsEditRead] = []


