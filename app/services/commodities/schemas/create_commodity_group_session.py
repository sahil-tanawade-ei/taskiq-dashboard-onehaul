from app.services.commodities.schemas.commodity_group_session import (
    CommodityGroupSessionCreate,
    CommodityGroupSessionRead,
)


class CreateCommodityGroupSessionRequest(CommodityGroupSessionCreate):
    pass


class CreateCommodityGroupSessionResponse(CommodityGroupSessionRead):
    pass
