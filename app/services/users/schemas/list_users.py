from typing import Any

from app.extensions.base_schema import BaseSchema


class DirectFilterFields(BaseSchema):
    id: int | None = None
    name: str | None = None
    email: str | list[str] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListUsersRequestDto(BaseSchema):
    filters: AllFilterFields | None = None
    page: int = 1
    page_limit: int = 20
    sort_by: str = "created_at"
    sort_order: str = "desc"
    pagination_data_required: bool = False


class ListUsersResponseDto(BaseSchema):
    data: list[dict[str, Any]]
    total_count: int
    page: int
    page_limit: int
    total_pages: int
