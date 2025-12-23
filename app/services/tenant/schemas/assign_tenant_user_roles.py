import enum

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.oh_admin_enums import ResourceRoleDataScope, ResourceFunction
from app.extensions.base_schema import BaseSchema


class RequestTenantUserRoles(BaseSchema):
    tenant_entity_ids: list[int] | None = None
    data_scope: ResourceRoleDataScope
    oh_role_ids: list[int]


class RequestTenantUserRoleAction(enum.Enum):
    CREATE = 'create'
    UPDATE = 'update'


class AssignTenantUserRolesRequest(BaseSchema):
    tenant_user_id: int
    platform_mode: PlatformModes = PlatformModes.ADMIN_CENTER
    role_configs: list[RequestTenantUserRoles]
    action: RequestTenantUserRoleAction


class AssignTenantUserRolesResponse(BaseSchema):
    tenant_user_id: int
