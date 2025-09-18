from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
from app.extensions.base_schema import BaseSchema


class CreateTenantUserFunctionalMappingRequest(BaseSchema):
    tenant_user_id: int
    platform_mode: PlatformModes = PlatformModes.LOGISTICS
    tenant_entity_id: int
    tenant_id: int | None = None
    tenant_product_unit_id: int | None = None
    tenant_entity_branch_id: int | None = None
    state: TenantUserFunctionalMappingState = TenantUserFunctionalMappingState.ACTIVE


class CreateTenantUserFunctionalMappingResponse(BaseSchema):
    id: int
    state: TenantUserFunctionalMappingState
    platform_mode: PlatformModes
