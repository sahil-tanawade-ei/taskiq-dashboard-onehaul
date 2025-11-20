from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceWithChargeRead,
)


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    service_type: ServiceType | None = None
    is_mandatory: bool | None = None
    utility_charge_code_service_id: int | list[int] | None = None
    transportation_mode: str | None = None

class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    applicable_at: str | list[str] | None = None
    except_ids: list[int] | None = None
    tenant_id: int | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========
class TypesensePagination(BaseSchema):
    total_count: int
    page: int
    page_limit: int
    total_pages: int

class ListTenantChargeCodeServicesRequest(BaseListRequestDto):
    filters: AllowedFilterFields | None = None
    sort_by: str | None = None
    sort_order: str | None = None
    typesense_pagination: list[TypesensePagination] | None = None

class ListTenantChargeCodeServicesResponse(BaseListResponseDto):
    data: list[TenantChargeCodeServiceWithChargeRead] | None = None
