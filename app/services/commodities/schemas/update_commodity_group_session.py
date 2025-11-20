from app.services.commodities.schemas.commodity_group_session import (
    CommodityGroupSessionRead,
    CommodityGroupSessionUpdate,
)


class UpdateCommodityGroupSessionRequest(CommodityGroupSessionUpdate):
    id: int


class UpdateCommodityGroupSessionResponse(CommodityGroupSessionRead):
    pass
