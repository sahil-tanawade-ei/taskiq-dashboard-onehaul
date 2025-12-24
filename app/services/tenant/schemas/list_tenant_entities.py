
from app.constants.enums.tenant_enums import TenantEntityState
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    short_name: str | None = None
    tenant_id: int | None = None
    state: TenantEntityState | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    tenant_user_id: int | None = None
    platform_mode: str | None = None

class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantEntitiesRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantEntitiesResponseDto(BaseListResponseDto):
    pass
