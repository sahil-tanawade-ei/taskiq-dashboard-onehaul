from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_user_role import TenantUserRoleCreate


class CreateTenantUserRoleRequest(TenantUserRoleCreate):
    pass


class CreateTenantUserRoleResponse(BaseSchema):
    id: int
    tenant_user_id: int
