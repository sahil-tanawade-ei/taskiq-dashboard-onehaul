from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.tenant.schemas.tenant_user_schema import TenantUserReadSummaryWithUser


class DirectFilterFields(BaseSchema):
    tenant_id: int | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    is_totp_mandatory: bool | None = None
    is_totp_exempted: bool | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantTotpUsersRequest(BaseListRequestDto):
    filters: AllowedFilterFields | None = None

class ListTenantUserAuthSettingBaseSchema(TenantUserReadSummaryWithUser):
    is_totp_mandatory: bool | None = None
    is_totp_exempted: bool | None = None


class ListTenantTotpUsersResponse(BaseListResponseDto):
    data: list[ListTenantUserAuthSettingBaseSchema] = []
