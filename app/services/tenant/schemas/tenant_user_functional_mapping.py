from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
from app.extensions.base_schema import BaseSchema
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.tenant.schemas.tenant_entity import TenantEntityRead


# ===================== Base & Create Schemas =====================


class BaseTenantUserFunctionalMapping(BaseSchema):
    tenant_entity_id: int
    tenant_user_id: int
    platform_mode: PlatformModes


class TenantUserFunctionalMappingCreate(BaseTenantUserFunctionalMapping):
    state: TenantUserFunctionalMappingState = TenantUserFunctionalMappingState.ACTIVE


# ===================== Read Schemas =====================

class TenantUserFunctionalMappingRead(BaseTenantUserFunctionalMapping):
    id: int
    state: TenantUserFunctionalMappingState


class TenantUserFunctionalMappingWithEntityRead(BaseTenantUserFunctionalMapping):
    id: int
    state: TenantUserFunctionalMappingState
    tenant_entity: TenantEntityRead


# ===================== Update Schemas =====================

class TenantUserFunctionalMappingUpdate(BaseSchema):
    id: int
    state: TenantUserFunctionalMappingState
