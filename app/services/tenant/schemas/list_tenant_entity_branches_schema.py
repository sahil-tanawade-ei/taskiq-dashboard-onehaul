from app.constants.enums.tenant_enums import TenantEntityBranchState
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchReadSummary


class DirectFilterFields(BaseSchema):
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    state: TenantEntityBranchState | None = None
    country_id: int | None = None
    is_auto_created: bool | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantEntityBranchesRequest(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantEntityBranchesResponse(BaseListResponseDto):
    data: list[TenantEntityBranchReadSummary] = []
