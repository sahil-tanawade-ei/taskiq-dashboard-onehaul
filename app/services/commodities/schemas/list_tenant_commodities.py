from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantCommoditiesRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantCommoditiesResponseDto(BaseListResponseDto):
    data: list[TenantCommodityRead] = []
