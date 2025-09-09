from app.constants.enums.tenant_user_auth_setting_enums import TenantUserAuthSettingState
from app.extensions.base_schema import BaseSchema


class VerifyTenantUserTotpAuthRequest(BaseSchema):
    totp: str | None = None
    id: int
    state: TenantUserAuthSettingState | None = None


class VerifyTenantUserTotpAuthResponse(BaseSchema):
    verified: bool = True