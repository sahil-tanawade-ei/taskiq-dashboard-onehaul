from app.extensions.base_schema import BaseSchema, BaseListResponseDto, BaseListRequestDto
from app.services.tenant.schemas.tenant_user_schema import TenantUserReadSummaryWithUser
from pydantic import field_validator, ValidationInfo


class DirectFilterFields(BaseSchema):
    tenant_id: int | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    mandatory_totp_tenant_user_ids: bool | None = None
    excluded_totp_tenant_user_ids: bool | None = None

    @field_validator('excluded_totp_tenant_user_ids')
    @classmethod
    def validate_exclusive_totp_filters(cls, v, info: ValidationInfo):
        """Ensure only one TOTP filter can be True at a time"""
        if v is True and info.data.get('mandatory_totp_tenant_user_ids') is True:
            raise ValueError("Only one of mandatory_totp_tenant_user_ids or excluded_totp_tenant_user_ids can be True")
        return v


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantTotpUsersRequest(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantTotpUsersResponse(BaseListResponseDto):
    data: list[TenantUserReadSummaryWithUser] = []
