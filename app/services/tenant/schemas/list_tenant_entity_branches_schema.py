from app.extensions.base_schema import BaseSchema, BaseListResponseDto, BaseListRequestDto
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchReadSummary
from app.constants.enums.tenant_enums import TenantEntityBranchState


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
