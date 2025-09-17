from app.constants.enums.tenant_enums import TenantProductSeatHierarchyType
from app.extensions.base_schema import BaseSchema
from app.services.product_seat.schema.tenant_product_seat_schema import TenantProductSeatReadSummary
from app.constants.enums.tenant_product_seat_enums import TenantProductSeatMappingState
from app.services.tenant.schemas.tenant_product_units_schema import OnboardTenantProductUnits


class BaseTenantProductSeatMapping(BaseSchema):
    tenant_id: int
    tenant_entity_id: int | None = None
    tenant_product_seat_id: int
    hierarchy_type: str
    tenant_entity_branch_id: int | None = None
    state: TenantProductSeatMappingState | None = None


class TenantProductSeatMappingCreate(BaseTenantProductSeatMapping):
    state: TenantProductSeatMappingState = TenantProductSeatMappingState.ACTIVE
    pass


class TenantProductSeatMappingRead(BaseTenantProductSeatMapping):
    id: int


class TenantProductSeatMappingUpdate(BaseSchema):
    id: int
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    tenant_product_seat_id: int | None = None
    hierarchy_type: str | None = None
    state: TenantProductSeatMappingState | None = None

class TenantProductSeatMappingReadSummary(BaseSchema):
    id: int
    tenant_id: int
    tenant_entity_id: int
    tenant_product_seat_id: int


class OnboardTenantProductSeatMapping(BaseSchema):
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    tenant_product_seat_id: int
    hierarchy_type: TenantProductSeatHierarchyType | None = None
    state: TenantProductSeatMappingState = TenantProductSeatMappingState.ACTIVE
    product_unit_name: str | None = None

class TenantProductSeatMappingWithDetails(TenantProductSeatMappingRead):
    tenant_product_seat: TenantProductSeatReadSummary | None = None