from datetime import datetime

from pydantic import BaseModel, field_validator, model_validator
from utility_app.constants.enums.global_enums import TradeType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateFreeDaysType,
    SeaFclFreightRateMovementType,
    SeaFclFreightRateState,
    SeaFclFreightRateTransportationMode, SeaFclFreightRateValidityBasis
)
from app.core.error_handler import AppValidationError
from app.extensions.base_schema import BaseSchema

class BaseSeaFclFreightRate(BaseSchema):
    rate_detail_id: int
    movement_type: SeaFclFreightRateMovementType
    movement_via_location_id: int | None = None
    origin_location_id: int
    origin_transportation_mode_leg1: SeaFclFreightRateTransportationMode | None = None
    pol_location_id1: int | None = None
    origin_transportation_mode_leg2: SeaFclFreightRateTransportationMode | None = None
    pol_location_id2: int | None = None
    pod_location_id1: int | None = None
    pod_transportation_mode_leg1: SeaFclFreightRateTransportationMode | None = None
    pod_location_id2: int | None = None
    pod_transportation_mode_leg2: SeaFclFreightRateTransportationMode | None = None
    destination_location_id: int
    operator_id: int
    commodity_id: int
    container_id: int
    trade_type: TradeType

    @model_validator(mode="after")
    def validate_transportation_modes(self):
        if self.origin_transportation_mode_leg1 and self.pol_location_id1 is None:
            raise AppValidationError(
                "POL Location ID 1 must be provided if origin transportation mode leg 1 is specified"
            )
        if self.origin_transportation_mode_leg2 and self.pol_location_id2 is None:
            raise AppValidationError(
                "POL Location ID 2 must be provided if origin transportation mode leg 2 is specified"
            )

        if self.pod_transportation_mode_leg1 and self.pod_location_id1 is None:
            raise AppValidationError(
                "POD Location ID 1 must be provided if POD transportation mode leg 1 is specified"
            )
        if self.pod_transportation_mode_leg2 and self.pod_location_id2 is None:
            raise AppValidationError(
                "POD Location ID 2 must be provided if POD transportation mode leg 2 is specified"
            )
        return self


class SeaFclFreightRateCreate(BaseSeaFclFreightRate):
    state: SeaFclFreightRateState = SeaFclFreightRateState.DRAFT


class SeaFclFreightRateRead(BaseSeaFclFreightRate):
    id: int
    serial_id: int
    state: SeaFclFreightRateState
