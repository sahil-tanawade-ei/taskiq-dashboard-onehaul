from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.sea_fcl_freight_rate import (
    BaseSeaFclFreightRate,
)


class CreateSeaFreightRateRequest(BaseSeaFclFreightRate):
    pass


class CreateSeaFreightRateResponse(BaseSchema):
    id: int
    serial_id: int
    rate_detail_id: int
