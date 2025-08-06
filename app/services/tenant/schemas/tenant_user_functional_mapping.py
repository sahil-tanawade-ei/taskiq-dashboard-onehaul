from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityRead


class BaseTenantUserFunctionalMapping(BaseSchema):
    tenant_entity_id: int
    tenant_user_id: int
    platform_mode: PlatformModes


class TenantUserFunctionalMappingCreate(BaseTenantUserFunctionalMapping):
    state: TenantUserFunctionalMappingState = TenantUserFunctionalMappingState.ACTIVE


class TenantUserFunctionalMappingEntityRead(BaseTenantUserFunctionalMapping):
    id: int
    state: TenantUserFunctionalMappingState


class TenantUserFunctionalMappingRead(BaseTenantUserFunctionalMapping):
    id: int
    state: TenantUserFunctionalMappingState


class TenantUserFunctionalMappingUpdate(BaseSchema):
    id: int
    state: TenantUserFunctionalMappingState
