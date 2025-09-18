from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_user_auth_setting_schema import TenantUserAuthSettingRead


class GetTenantUserAuthConfigsRequest(BaseSchema):
    tenant_user_id: int
    tenant_id: int

class GetTenantUserAuthConfigsResponse(BaseSchema):
    tenant_user_id: int
    auth_settings: TenantUserAuthSettingRead | None = None
    is_totp_mandatory: bool = False
