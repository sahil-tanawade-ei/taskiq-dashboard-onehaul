from app.constants.enums.tenant_enums import TenantUserAuthSettingState
from app.extensions.base_schema import BaseSchema


class VerifyTenantUserTotpAuthRequest(BaseSchema):
    totp: str | None = None
    id: int | None = None
    tenant_user_id: int | None = None
    session_id: int | None = None
    is_login_flow: bool = False
    user_id: int | None = None
    state: TenantUserAuthSettingState | None = None


class VerifyTenantUserTotpAuthResponse(BaseSchema):
    verified: bool = True
    active_session_counts: int | None = 0
    is_max_session_limit_reached: bool | None = False
