from app.services.tenant.schemas.tenant_user_auth_setting_schema import TenantUserAuthSettingRead, \
    TenantUserAuthSettingCreate


class CreateTenantUserAuthSettingRequest(TenantUserAuthSettingCreate):
    pass

class CreateTenantUserAuthSettingResponse(TenantUserAuthSettingRead):
    pass