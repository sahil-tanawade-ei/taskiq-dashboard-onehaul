from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead
from app.services.charge_codes.schemas.tenant_charge_code_service import TenantChargeCodeServiceRead

class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    service_type: ServiceType | None = None
    is_mandatory: bool | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantChargeCodeServicesRequest(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class TenantChargeCodeServicesObj(TenantChargeCodeServiceRead):
    tenant_charge_code: TenantChargeCodeRead


class ListTenantChargeCodeServicesResponse(BaseListResponseDto):
    data: list[TenantChargeCodeServicesObj] | None = None
