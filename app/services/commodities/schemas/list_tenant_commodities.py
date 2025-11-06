from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    chapter: str | None = None
    heading: str | None = None
    sub_heading: str | None = None
    utility_commodity_id: int | list[int] | None = None
    level: int | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    chapter_not_null: bool | None = None
    heading_not_null: bool | None = None
    sub_heading_not_null: bool | None = None
    group_type: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========
class TypesensePagination(BaseSchema):
    total_count: int
    page: int
    page_limit: int
    total_pages: int

class ListTenantCommoditiesRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None
    sort_by: str | None = None
    sort_order: str | None = None
    typesense_pagination: list[TypesensePagination] | None = None

class ListTenantCommoditiesResponseDto(BaseListResponseDto):
    data: list[TenantCommodityRead] = []
