from app.extensions.base_schema import BaseSchema
from app.constants.enums.tenant_user_auth_setting_enums import TenantUserAuthSettingState


class TenantUserAuthSettingSchema(BaseSchema):
    tenant_user_id: int
    tenant_id: int
    is_mfa_mandatory: bool = False
    mfa_state: TenantUserAuthSettingState | None = TenantUserAuthSettingState.PENDING


class TenantUserAuthSettingUpdate(BaseSchema):
    id: int
    tenant_user_id: int | None = None
    tenant_id: int | None = None
    is_mfa_mandatory: bool = False
    mfa_state: TenantUserAuthSettingState | None = None



class TenantUserAuthSettingRead(TenantUserAuthSettingSchema):
    id: int

class TenantUserAuthSettingCreate(TenantUserAuthSettingSchema):
    pass
