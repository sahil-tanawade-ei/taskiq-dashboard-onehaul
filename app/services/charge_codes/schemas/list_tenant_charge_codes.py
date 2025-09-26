from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceSummaryRead,
)


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    code: str | None = None
    utility_charge_code_id: int | list[int] | None = None
    applied_at: ChargeCodeApplicability | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    service_type: ServiceType | list[ServiceType] | str | list[str] | None = None
    except_ids: list[int] | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========
class TypesensePagination(BaseSchema):
    total_count: int
    page: int
    page_limit: int
    total_pages: int

class ListTenantChargeCodesRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None
    sort_by: str | None = None
    sort_order: str | None = None
    typesense_pagination: list[TypesensePagination] | None = None

class ListTenantChargeCodeServices(TenantChargeCodeRead):
    services: list[TenantChargeCodeServiceSummaryRead] | None = None


class ListTenantChargeCodesResponseDto(BaseListResponseDto):
    data: list[ListTenantChargeCodeServices] | None = None
