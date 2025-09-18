from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.create_tenant_user_auth_setting_schema import (
    CreateTenantUserAuthSettingRequest,
)
from app.services.tenant.schemas.upsert_tenant_preference_schema import (
    UpsertTenantPreferenceRequest,
)


class SetTenantTotpConfigsRequest(BaseSchema):
    tenant_id: int | None = None
    tenant_preference: UpsertTenantPreferenceRequest | None = None
    mandatory_totp_tenant_user_ids: list[int] | None = None
    excluded_totp_tenant_user_ids: list[int] | None = None

class SetTenantTotpConfigsResponse(BaseSchema):
    message: str | None = None