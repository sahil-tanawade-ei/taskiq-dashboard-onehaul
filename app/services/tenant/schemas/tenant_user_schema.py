from app.constants.enums.tenant_enums import TenantUserLoginMethod
from app.extensions.base_schema import BaseSchema


class TenantUserCreate(BaseSchema):
    user_id: int | None = None
    allowed_login_methods: list[str] = [TenantUserLoginMethod.DEFAULT_LOGIN_METHOD.value]
