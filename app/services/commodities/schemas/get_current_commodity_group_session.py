from app.constants.enums.commodity_enums import (
    TenantCommodityGroupMappingSessionState,
    TenantCommodityGroupMappingSessionType,
)
from app.extensions.base_schema import BaseSchema
from app.services.commodities.schemas.commodity_group_session import CommodityGroupSessionRead


class GetCurrentCommodityGroupSessionRequest(BaseSchema):
    commodity_group_id: int
    session_type: TenantCommodityGroupMappingSessionType | None = None
    state: TenantCommodityGroupMappingSessionState | None = None


class GetCurrentCommodityGroupSessionResponse(CommodityGroupSessionRead):
    pass
