from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
from app.constants.enums.global_enums import PlatformModes


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    tenant_user_id: int | None = None
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    tenant_entity_branch_id: int | None = None
    tenant_product_unit_id: int | None = None
    platform_mode: PlatformModes | None = None
    state: TenantUserFunctionalMappingState | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantUserFunctionalMappingsRequestDto(BaseListRequestDto):
    function_type: str
    filters: AllowedFilterFields | None = None


class ListTenantUserFunctionalMappingsResponseDto(BaseListResponseDto):
    pass

