from app.constants.enums.commodity_enums import TenantCommodityMappingDisplayState
from app.extensions.base_schema import BaseSchema


class BaseTenantCommodityMapping(BaseSchema):
    tenant_commodity_group_id: int
    parent_tenant_commodity_id: int
    child_tenant_commodity_id: int
    state: str
    display_state: int


class TenantCommodityMappingCreate(BaseTenantCommodityMapping):
    display_state: int = TenantCommodityMappingDisplayState.UNSELECTED.value


class TenantCommodityMappingRead(BaseTenantCommodityMapping):
    id: int


class TenantCommodityMappingUpdate(BaseSchema):
    tenant_commodity_group_id: int | None = None
    parent_tenant_commodity_id: int | None = None
    child_tenant_commodity_id: int | None = None
    state: str | None = None
    display_state: int | None = None
    id: int | None = None
