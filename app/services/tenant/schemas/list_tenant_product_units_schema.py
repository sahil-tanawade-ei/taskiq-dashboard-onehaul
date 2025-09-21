from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.tenant.schemas.tenant_product_units_schema import (
    TenantProductUnitsWithDetails,
)


class DirectFilterFields(BaseSchema):
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    tenant_product_seat_id: int | None = None
    tenant_entity_branch_id: int | None = None
    state: str | None = None
    id: int | list[int] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantProductUnitsRequest(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantProductUnitsResponse(BaseListResponseDto):
    data: list[TenantProductUnitsWithDetails] = []
