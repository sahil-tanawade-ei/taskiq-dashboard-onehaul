
from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantEntityUserFunctionalMappingState
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityRead


class TenantUserFunctionalMappingCreate(BaseSchema):
    tenant_entity_id: int
    tenant_user_id: int
    platform_mode: str | PlatformModes
    state: str = TenantEntityUserFunctionalMappingState.ACTIVE


class TenantUserFunctionalMappingEntityRead(BaseSchema):
    id: int
    tenant_entity_id: int
    tenant_user_id: int
    state: str | TenantEntityUserFunctionalMappingState
    platform_mode: str | PlatformModes
    tenant_entity: TenantEntityRead | None = None

class TenantUserFunctionalMappingRead(BaseSchema):
    id: int
    tenant_entity_id: int
    tenant_user_id: int
    state: str | TenantEntityUserFunctionalMappingState
    platform_mode: str | PlatformModes

class TenantUserFunctionalMappingUpdate(BaseSchema):
    id: int
    state: str | TenantEntityUserFunctionalMappingState
