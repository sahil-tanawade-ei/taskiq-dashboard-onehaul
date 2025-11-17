from app.constants.enums.tenant_enums import TenantEntityBranchState, TenantState
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    TenantProductSeatMappingRead,
)
from app.services.tenant.schemas.tenant_product_units_schema import TenantProductUnitsWithDetails


class BaseTenantEntityBranch(BaseSchema):
    tenant_id: int
    tenant_entity_id: int
    name: str
    short_name: str | None = None
    country_id: int | None = None
    is_auto_created: bool = False


class TenantEntityBranchCreate(BaseTenantEntityBranch):
    tenant_id: int | None = None
    state: TenantEntityBranchState = TenantEntityBranchState.ACTIVE

class TenantEntityBranchRead(BaseTenantEntityBranch):
    id: int
    state: TenantEntityBranchState | None = None

class TenantEntityBranchWithProductUnits(TenantEntityBranchRead):
    product_units: list[TenantProductUnitsWithDetails] = []
    functional_mappings_count: int | None = 0
    product_seat_mappings_count: int = 0
    product_seat_mappings: list[TenantProductSeatMappingRead] | None = None


class TenantEntityBranchUpdate(BaseSchema):
    id: int
    name: str | None = None
    short_name: str | None = None
    country_id: int | None = None
    state: TenantState | None = None
    is_auto_created: bool | None = None


class TenantEntityBranchReadSummary(BaseSchema):
    id: int
    name: str
    short_name: str | None = None
    state: TenantState | None = None
    is_auto_created: bool = False


class OnboardTenantEntityBranch(BaseSchema):
    name: str
    short_name: str | None = None
    country_id: int | None = None
    state: TenantState = TenantState.ACTIVE
    is_auto_created: bool = False
