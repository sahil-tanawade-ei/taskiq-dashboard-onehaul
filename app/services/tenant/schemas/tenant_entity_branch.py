from app.extensions.base_schema import BaseSchema
from app.constants.enums.tenant_enums import TenantState, TenantEntityBranchState
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import TenantProductSeatMappingWithDetails


class BaseTenantEntityBranch(BaseSchema):
    tenant_id: int
    tenant_entity_id: int
    name: str
    nickname: str | None = None
    country_id: int | None = None
    is_auto_created: bool = False


class TenantEntityBranchCreate(BaseTenantEntityBranch):
    tenant_id: int | None = None
    state: TenantEntityBranchState = TenantEntityBranchState.ACTIVE

class TenantEntityBranchRead(BaseTenantEntityBranch):
    id: int
    state: TenantEntityBranchState | None = None

class TenantEntityBranchWithProductUnits(TenantEntityBranchRead):
    product_seat_mappings: list[TenantProductSeatMappingWithDetails] = []
    functional_mappings_count: int | None = None
    product_units_count: int | None = None
    product_seat_mappings_count: int = 0
    tenant_user_functional_mappings_count: int = 0


class TenantEntityBranchUpdate(BaseSchema):
    id: int
    name: str | None = None
    nickname: str | None = None
    country_id: int | None = None
    state: TenantState | None = None
    is_auto_created: bool | None = None


class TenantEntityBranchReadSummary(BaseSchema):
    id: int
    name: str
    nickname: str | None = None
    state: TenantState | None = None
    is_auto_created: bool = False


class OnboardTenantEntityBranch(BaseSchema):
    name: str
    nickname: str | None = None
    country_id: int | None = None
    state: TenantState = TenantState.ACTIVE
    is_auto_created: bool = False
