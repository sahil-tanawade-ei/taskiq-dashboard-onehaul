from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.oh_admin_enums import ResourceRoleDataScope, ResourceFunction
from app.constants.enums.tenant_enums import TenantUserRoleState
from app.extensions.base_schema import BaseSchema


class BaseTenantUserRole(BaseSchema):
    tenant_user_id: int
    user_id: int
    platform_mode: PlatformModes
    tenant_product_seat_id: int | None = None
    tenant_product_unit_id: int | None = None
    tenant_entity_id: int | None = None
    tenant_entity_branch_id: int | None = None
    oh_role_id: int
    reporting_manager_id: int | None = None
    data_scope: ResourceRoleDataScope
    role_function: ResourceFunction | None = None


class TenantUserRoleCreate(BaseTenantUserRole):
    state: TenantUserRoleState = TenantUserRoleState.ACTIVE


class TenantUserRoleRead(BaseTenantUserRole):
    id: int
    state: TenantUserRoleState


class TenantUserRoleReadSummary(BaseSchema):
    id: int
