from pydantic import model_validator

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
from app.core.error_handler import AppValidationError
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityRead
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchReadSummary
from app.services.tenant.schemas.tenant_product_units_schema import TenantProductUnitsRead
from app.services.tenant.schemas.tenant_user_schema import TenantUserRead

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

    @model_validator(mode="after")
    def ensure_branch_if_product_unit(self, ):
        branch = self.tenant_entity_branch_id
        product_unit = self.tenant_product_unit_id

        if product_unit is not None and branch is None:
            raise AppValidationError(
                details={
                    "tenant_entity_branch_id":
                        "Tenant entity branch must be provided if tenant product unit is specified."
                }
            )
        return self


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
    tenant_user: TenantUserRead | None = None


# ===================== Update Schemas =====================

class TenantUserFunctionalMappingUpdate(BaseSchema):
    id: int
    state: TenantUserFunctionalMappingState | None = None
