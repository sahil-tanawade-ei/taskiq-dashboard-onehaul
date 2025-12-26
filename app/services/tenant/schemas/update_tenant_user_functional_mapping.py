from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.create_tenant_user_functional_mapping import RequestTenantUserRole


class UpdateTenantUserFunctionalMappingRequest(BaseSchema):
    id: int
    tenant_entity_branch_id: int | None = None
    tenant_product_unit_id: int | None = None
    state: TenantUserFunctionalMappingState | None = None
    tenant_user_roles: list[RequestTenantUserRole] | None = None


class UpdateTenantUserFunctionalMappingResponse(BaseSchema):
    id: int
    state: TenantUserFunctionalMappingState
    platform_mode: PlatformModes
