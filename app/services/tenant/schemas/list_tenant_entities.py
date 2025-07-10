from typing import Any

from app.extensions.base_schema import BaseSchema


class DirectFilterFields(BaseSchema):
    id: int | None | None = None
    short_name: str | None | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantEntitiesRequestDto(BaseSchema):
    filters: AllowedFilterFields | None = None
    page: int = 1
    page_limit: int = 20
    sort_by: str = "created_at"
    sort_order: str = "desc"
    pagination_data_required: bool = False


class ListTenantEntitiesResponseDto(BaseSchema):
    data: list[dict[str, Any]]
    total_count: int
    page: int
    page_limit: int
    total_pages: int
