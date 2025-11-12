from app.constants.enums.commodity_enums import TenantCommodityMappingSelectionState
from app.extensions.base_schema import BaseSchema


class BaseTenantCommodityMapping(BaseSchema):
    tenant_commodity_group_id: int
    parent_tenant_commodity_id: int | None = None
    child_tenant_commodity_id: int
    state: str
    display_state: str


class TenantCommodityMappingCreate(BaseTenantCommodityMapping):
    display_state: str = TenantCommodityMappingSelectionState.UNSELECTED.value


class TenantCommodityMappingRead(BaseTenantCommodityMapping):
    id: int


class TenantCommodityMappingUpdate(BaseSchema):
    tenant_commodity_group_id: int | None = None
    parent_tenant_commodity_id: int | None = None
    child_tenant_commodity_id: int | None = None
    state: str | None = None
    display_state: str | None = None
    id: int | None = None
