from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.operators.schemas.tenant_operator import TenantOperatorRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    type: str | None = None
    utility_operator_id: int | list[int] | None = None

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
    
class ListTenantOperatorsRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None
    sort_by: str | None = None
    sort_order: str | None = None
    typesense_pagination: list[TypesensePagination] | None = None

class ListTenantOperatorsResponseDto(BaseListResponseDto):
    data: list[TenantOperatorRead] = []
