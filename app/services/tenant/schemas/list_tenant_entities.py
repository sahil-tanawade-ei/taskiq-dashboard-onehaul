
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    short_name: str | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    tenant_entity_user_id: int | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantEntitiesRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantEntitiesResponseDto(BaseListResponseDto):
    pass
