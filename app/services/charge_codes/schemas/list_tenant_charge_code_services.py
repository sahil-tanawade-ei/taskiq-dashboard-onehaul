from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto
from app.services.charge_codes.schemas.tenant_charge_code_service import TenantChargeCodeServiceWithChargeRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    service_type: str | None = None
    is_mandatory: int | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantChargeCodeServicesRequest(BaseListRequestDto):
    filters: AllowedFilterFields | None = None



class ListTenantChargeCodeServicesResponse(BaseListResponseDto):
    data: list[TenantChargeCodeServiceWithChargeRead] | None = None
