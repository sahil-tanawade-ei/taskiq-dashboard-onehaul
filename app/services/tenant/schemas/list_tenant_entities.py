
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    short_name: str | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantEntitiesRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantEntitiesResponseDto(BaseListResponseDto):
    pass
