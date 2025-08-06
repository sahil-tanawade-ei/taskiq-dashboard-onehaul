from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    code: str | None = None
    utility_charge_code_id: int | None = None
    applied_at: str | None = None

class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantChargeCodesRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantChargeCodesResponseDto(BaseListResponseDto):
    data: list[TenantChargeCodeRead] = []
