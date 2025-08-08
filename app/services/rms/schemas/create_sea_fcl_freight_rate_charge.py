from pydantic import Field

from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.sea_fcl_freight_rate_charge import BaseSeaFclFreightRateCharge


class CreateSeaFclFreightRateChargeRequest(BaseSeaFclFreightRateCharge):
    pass


class CreateFclFreightRateChargeResponse(BaseSchema):
    id: int
    sea_fcl_freight_rate_id: int
    sea_fcl_freight_rate_service_id: int
