from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.oh_admin_enums import ResourceRoleDataScope, ResourceFunction
from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
from app.extensions.base_schema import BaseSchema


class RequestTenantUserRole(BaseSchema):
    reporting_manager_id: int
    oh_role_ids: list[int]
    data_scope: ResourceRoleDataScope
    role_function: ResourceFunction


class CreateTenantUserFunctionalMappingRequest(BaseSchema):
    tenant_user_id: int
    platform_mode: PlatformModes = PlatformModes.LOGISTICS
    tenant_entity_id: int
    tenant_id: int | None = None
    tenant_product_unit_id: int | None = None
    tenant_entity_branch_id: int | None = None
    tenant_user_roles: list[RequestTenantUserRole] | None = None
    state: TenantUserFunctionalMappingState = TenantUserFunctionalMappingState.ACTIVE


class CreateTenantUserFunctionalMappingResponse(BaseSchema):
    id: int
    state: TenantUserFunctionalMappingState
    platform_mode: PlatformModes
