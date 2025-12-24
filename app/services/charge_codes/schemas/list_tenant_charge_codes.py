from datetime import datetime

from utility_app.constants.enums.charge_code_enums import (
    ApplicableUnitTypes,
    ChargeCategory,
    ChargeCodeApplicability,
    ChargeCodeState,
)
from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeSummaryRead
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceSummaryRead,
)
from app.services.tenant.schemas.tenant_entity import TenantEntityRead
from app.services.users.schemas.user_schema import UserReadSummary


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    code: str | None = None
    utility_charge_code_id: int | list[int] | None = None
    applicability: ChargeCodeApplicability | list[ChargeCodeApplicability] | None = None
    default_unit: ApplicableUnitTypes | list[ApplicableUnitTypes] | None = None
    charge_category: ChargeCategory | list[ChargeCategory] | None = None
    created_by_id: int | list[int] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    service_type: ServiceType | list[ServiceType] | str | list[str] | None = None
    except_ids: list[int] | None = None
    tenant_entity_ids: list[int] | None = None
    charge_code_state: ChargeCodeState | list[ChargeCodeState] | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    oh_tenant_id: int | None = None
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
    entity_data_required: bool = False
    typesense_pagination: list[TypesensePagination] | None = None


class ListTenantChargeCodeWithServices(TenantChargeCodeSummaryRead):
    tenant_entities: list[TenantEntityRead] | None = None
    services: list[TenantChargeCodeServiceSummaryRead] | None = None
    created_by: UserReadSummary | None = None


class ListTenantChargeCodesResponseDto(BaseListResponseDto):
    data: list[ListTenantChargeCodeWithServices] | None = None
