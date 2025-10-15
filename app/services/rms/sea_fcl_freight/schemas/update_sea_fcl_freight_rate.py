from app.constants.enums.rms_enums import SeaFclFreightRateState
from app.extensions.base_schema import BaseSchema
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate import SeaFclFreightRateUpdate


class UpdateSeaFclFreightRateRequest(SeaFclFreightRateUpdate):
    state: SeaFclFreightRateState | None = None
    id: int


class UpdateSeaFclFreightRateResponse(BaseSchema):
    id: int
