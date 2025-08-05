from app.extensions.base_schema import BaseSchema
from app.constants.enums.tenant_enums import TenantEntityUserFunctionalMappingState

from app.constants.enums.global_enums import PlatformModes


class CreateTenantUserFunctionalMappingRequest(BaseSchema):
    tenant_user_id: int
    platform_mode: str = PlatformModes.LOGISTICS
    tenant_entity_id: int
    state: str = TenantEntityUserFunctionalMappingState.ACTIVE


class CreateTenantUserFunctionalMappingResponse(BaseSchema):
    id: int
    state: str | TenantEntityUserFunctionalMappingState
    platform_mode: str | PlatformModes
