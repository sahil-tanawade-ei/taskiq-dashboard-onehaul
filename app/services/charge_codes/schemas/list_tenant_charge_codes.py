from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantChargeCodesRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantChargeCodesResponseDto(BaseListResponseDto):
    data: list[TenantChargeCodeRead] = []
