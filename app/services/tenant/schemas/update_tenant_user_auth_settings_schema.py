from app.services.tenant.schemas.tenant_user_auth_setting_schema import TenantUserAuthSettingUpdate, \
    TenantUserAuthSettingRead


class UpdateTenantUserAuthSettingRequest(TenantUserAuthSettingUpdate):
    pass


class UpdateTenantUserAuthSettingResponse(TenantUserAuthSettingRead):
    pass
