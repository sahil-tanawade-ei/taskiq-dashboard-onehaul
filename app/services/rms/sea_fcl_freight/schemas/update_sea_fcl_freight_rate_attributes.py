from app.extensions.base_schema import BaseSchema
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_attributes import (
    CreateSeaFclFreightRateAttributesRequest,
)


class UpdateSeaFclFreightRateAttributesRequest(CreateSeaFclFreightRateAttributesRequest):
    pass

class UpdateSeaFclFreightRateAttributesResponse(BaseSchema):
    sea_fcl_freight_rate_id: int