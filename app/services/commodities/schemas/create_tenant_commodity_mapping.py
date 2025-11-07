from app.constants.enums.commodity_enums import TenantCommodityMappingDisplayState
from app.extensions.base_schema import BaseSchema


class CreateTenantCommodityMappingRequest(BaseSchema):
    tenant_commodity_group_id: int
    parent_tenant_commodity_id: int
    child_tenant_commodity_id: int
    state: str
    display_state: int = TenantCommodityMappingDisplayState.UNSELECTED.value


class CreateTenantCommodityMappingResponse(BaseSchema):
    id: int
    tenant_commodity_group_id: int
    parent_tenant_commodity_id: int
    child_tenant_commodity_id: int
    state: str
    display_state: int

