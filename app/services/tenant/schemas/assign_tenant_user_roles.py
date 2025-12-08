from app.constants.enums.global_enums import PlatformModes
from app.extensions.base_schema import BaseSchema


class RequestTenantUserRoles(BaseSchema):
    oh_role_id: int
    tenant_entity_ids: list[int] | None = None


class AssignTenantUserRolesRequest(BaseSchema):
    tenant_user_id: int
    platform_mode: PlatformModes = PlatformModes.ADMIN_CENTER
    role_configs: list[RequestTenantUserRoles]


class AssignTenantUserRolesResponse(BaseSchema):
    tenant_user_id: int
