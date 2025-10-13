from app.constants.enums.rms_enums import SeaFclFreightRateState
from app.extensions.base_schema import BaseSchema


class UpdateSeaFclFreightRateStateRequest(BaseSchema):
    id: int
    state: SeaFclFreightRateState = SeaFclFreightRateState.REVIEWED


class UpdateSeaFclFreightRateStateResponse(BaseSchema):
    id: int
