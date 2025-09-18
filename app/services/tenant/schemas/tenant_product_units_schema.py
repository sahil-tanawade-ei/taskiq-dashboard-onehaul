from app.extensions.base_schema import BaseSchema
from app.services.product_seat.schema.tenant_product_seat_schema import TenantProductSeatReadSummary
from app.constants.enums.tenant_enums import TenantProductUnitState


class BaseTenantProductUnits(BaseSchema):
    tenant_id: int | None = None
    tenant_entity_id: int
    tenant_product_seat_id: int
    name: str | None = None
    tenant_product_seat_mapping_id: int | None = None
    tenant_entity_branch_id: int | None = None


class TenantProductUnitsCreate(BaseTenantProductUnits):
    state: TenantProductUnitState = TenantProductUnitState.ACTIVE


class TenantProductUnitsRead(BaseTenantProductUnits):
    id: int
    name: str | None = None
    state: TenantProductUnitState | None = None

class TenantProductUnitsUpdate(BaseSchema):
    id: int
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    tenant_product_seat_id: int | None = None
    tenant_entity_branch_id: int | None = None
    name: str | None = None
    state: TenantProductUnitState | None = None


class TenantProductUnitsReadSummary(BaseSchema):
    id: int
    tenant_id: int
    tenant_entity_id: int
    tenant_product_seat_id: int
    tenant_entity_branch_id: int | None = None


class OnboardTenantProductUnits(BaseSchema):
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    name: str | None = None
    tenant_product_seat_id: int
    tenant_product_seat_mapping_id: int | None = None
    tenant_entity_branch_id: int | None = None
    state: TenantProductUnitState
    product_unit_name: str | None = None



class TenantProductUnitsWithDetails(TenantProductUnitsRead):
    tenant_product_seat: TenantProductSeatReadSummary | None = None
    functional_mappings_count: int | None = 0
