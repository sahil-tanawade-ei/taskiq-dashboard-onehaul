from utility_app.constants.enums.charge_code_enums import ChargeCodeState, ChargeCodeServiceState
from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceWithChargeRead,
)


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    service_type: ServiceType | list[ServiceType] | None = None
    is_mandatory: bool | None = None
    state: ChargeCodeServiceState | None = ChargeCodeServiceState.ACTIVE
    utility_charge_code_service_id: int | list[int] | None = None
    is_default: bool | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    applicability: str | list[str] | None = None
    except_ids: list[int] | None = None
    tenant_entity_ids: int | list[int] | None = None
    charge_code_state: ChargeCodeState | list[ChargeCodeState] | None = ChargeCodeState.ACTIVE


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    oh_tenant_id: int | None = None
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
