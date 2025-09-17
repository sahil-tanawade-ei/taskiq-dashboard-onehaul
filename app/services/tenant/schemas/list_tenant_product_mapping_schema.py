from app.constants.enums.tenant_enums import TenantProductSeatHierarchyType
from app.extensions.base_schema import BaseSchema, BaseListResponseDto, BaseListRequestDto
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import TenantProductSeatMappingWithDetails
from app.constants.enums.tenant_product_seat_enums import TenantProductSeatMappingState


class DirectFilterFields(BaseSchema):
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    tenant_entity_branch_id: int | None = None
    tenant_product_seat_id: int | None = None
    hierarchy_type: TenantProductSeatHierarchyType | None = None
    state: TenantProductSeatMappingState | None = None
    id: int | list[int] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantProductMappingRequest(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantProductMappingResponse(BaseListResponseDto):
    data: list[TenantProductSeatMappingWithDetails] = []
