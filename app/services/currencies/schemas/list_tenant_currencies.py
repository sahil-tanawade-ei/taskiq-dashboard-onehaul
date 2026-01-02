from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.currencies.schemas.tenant_currency import ListTenantCurrencyRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    utility_currency_id: int | list[int] | None = None
    alphabetic_code: str | list[int] | None = None

class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========
class TypesensePagination(BaseSchema):
    total_count: int
    page: int
    page_limit: int
    total_pages: int
    
class ListTenantCurrenciesRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None
    sort_by: str | None = None
    sort_order: str | None = None
    typesense_pagination: list[TypesensePagination] | None = None

class ListTenantCurrenciesResponseDto(BaseListResponseDto):
    data: list[ListTenantCurrencyRead] = []
    