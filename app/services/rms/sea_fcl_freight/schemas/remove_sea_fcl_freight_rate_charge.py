from app.extensions.base_schema import BaseSchema


class RemoveSeaFclFreightRateChargeRequest(BaseSchema):
    id: int


class RemoveSeaFclFreightRateChargeResponse(BaseSchema):
    id: int
    sea_fcl_freight_rate_id: int
