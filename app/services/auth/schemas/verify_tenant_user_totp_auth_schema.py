from app.constants.enums.tenant_user_auth_setting_enums import TenantUserAuthSettingState
from app.extensions.base_schema import BaseSchema


class VerifyTenantUserTotpAuthRequest(BaseSchema):
    totp: str | None = None
    id: int | None = None
    tenant_user_id: int | None = None
    session_id: str | None = None
    is_login_flow: bool = False
    state: TenantUserAuthSettingState | None = None


class VerifyTenantUserTotpAuthResponse(BaseSchema):
    verified: bool = True