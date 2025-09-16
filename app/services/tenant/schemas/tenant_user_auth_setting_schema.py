from app.constants.enums.tenant_user_auth_setting_enums import (
    TenantUserAuthSettingState,
    TenantUserAuthSettingTotpState,
)
from app.extensions.base_schema import BaseSchema
from app.services.users.schemas.user_schema import UserRead


class TenantUserAuthSettingSchema(BaseSchema):
    tenant_user_id: int
    tenant_id: int
    totp_state: TenantUserAuthSettingTotpState | None = TenantUserAuthSettingTotpState.PENDING
    is_totp_mandatory: bool | None = False
    is_totp_exempted: bool | None = False

class TenantUserAuthSettingUpdate(BaseSchema):
    id: int
    tenant_user_id: int | None = None
    tenant_id: int | None = None
    totp_state: TenantUserAuthSettingTotpState | None = None
    state: TenantUserAuthSettingState | None = None


class TenantUserAuthSettingRead(TenantUserAuthSettingSchema):
    id: int
    state: TenantUserAuthSettingState



class TenantUserAuthSettingReadSecret(TenantUserAuthSettingRead):
    totp_secret: str | None = None


class TenantUserAuthSettingCreate(TenantUserAuthSettingSchema):
    totp_state: TenantUserAuthSettingTotpState = TenantUserAuthSettingTotpState.PENDING
    state: TenantUserAuthSettingState = TenantUserAuthSettingState.ACTIVE


class TenantUserAuthSettingWithUser(TenantUserAuthSettingSchema):
    id: int
    user: UserRead | None = None
