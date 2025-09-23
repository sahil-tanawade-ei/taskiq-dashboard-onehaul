from app.constants.enums.tenant_enums import TenantPreferenceType
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_preference_schema import TenantPreferenceRead


class GetTenantPreferenceDetailsResponse(BaseSchema):
    default_login_methods: TenantPreferenceRead | None = None
    allowed_login_methods: TenantPreferenceRead | None = None
    totp_implementation: TenantPreferenceRead | None = None
    preference_types: list[str] | None = None
    login_methods: list[str] | None = None
    mandatory_totp_tenant_user_ids: list[int] | None = None
    excluded_totp_tenant_user_ids: list[int] | None = None
    tenant_totp_implementations: dict | None = None


class GetTenantPreferenceDetailsRequest(BaseSchema):
    tenant_id: int
    preference_type: TenantPreferenceType | None = None
