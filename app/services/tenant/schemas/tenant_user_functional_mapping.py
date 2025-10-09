from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityRead
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchReadSummary
from app.services.tenant.schemas.tenant_product_units_schema import TenantProductUnitsRead

# ===================== Base & Create Schemas =====================


class BaseTenantUserFunctionalMapping(BaseSchema):
    tenant_entity_id: int
    tenant_user_id: int
    tenant_id: int
    platform_mode: PlatformModes
    tenant_entity_branch_id: int | None = None
    tenant_product_unit_id: int | None = None

class TenantUserFunctionalMappingCreate(BaseTenantUserFunctionalMapping):
    state: TenantUserFunctionalMappingState = TenantUserFunctionalMappingState.ACTIVE


# ===================== Read Schemas =====================

class TenantUserFunctionalMappingRead(BaseTenantUserFunctionalMapping):
    id: int
    state: TenantUserFunctionalMappingState

class TenantUserFunctionalMappingWithEntity(BaseTenantUserFunctionalMapping):
    id: int
    state: TenantUserFunctionalMappingState
    tenant_entity: TenantEntityRead



class TenantUserFunctionalMappingWithEntityRead(BaseTenantUserFunctionalMapping):
    id: int
    state: TenantUserFunctionalMappingState
    tenant_entity: TenantEntityRead
    tenant_entity_branch: TenantEntityBranchReadSummary | None = None
    tenant_product_unit: TenantProductUnitsRead | None = None


# ===================== Update Schemas =====================

class TenantUserFunctionalMappingUpdate(BaseSchema):
    id: int
    state: TenantUserFunctionalMappingState
