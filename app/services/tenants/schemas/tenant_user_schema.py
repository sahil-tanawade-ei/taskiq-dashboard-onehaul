from pydantic import Field

from app.extensions.base_schema import BaseSchema
from app.services.tenants.tenant_constants import TENANT_USER_DEFAULT_LOGIN_METHOD


class TenantUserCreate(BaseSchema):
    tenant_id: int
    user_id: int
    allowed_login_methods: list[str] = Field(
        default_factory=lambda: [TENANT_USER_DEFAULT_LOGIN_METHOD]
    )
