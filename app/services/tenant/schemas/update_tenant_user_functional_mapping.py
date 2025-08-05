from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantEntityUserFunctionalMappingState
from app.extensions.base_schema import BaseSchema


class UpdateTenantUserFunctionalMappingRequest(BaseSchema):
    id: int
    state: str = TenantEntityUserFunctionalMappingState


class UpdateTenantUserFunctionalMappingResponse(BaseSchema):
    id: int
    state: str | TenantEntityUserFunctionalMappingState
    platform_mode: str | PlatformModes

