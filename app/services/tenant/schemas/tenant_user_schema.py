from app.constants.enums.tenant_enums import TenantUserLoginMethods
from app.extensions.base_schema import BaseSchema


class TenantUserCreate(BaseSchema):
    user_id: int | None = None
    allowed_login_methods: list[str] = [TenantUserLoginMethods.DEFAULT_LOGIN_METHOD.value]
