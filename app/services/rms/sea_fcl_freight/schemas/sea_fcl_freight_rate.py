from utility_app.constants.enums.global_enums import TradeType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateMovementType,
    SeaFclFreightRateState,
    SeaFclFreightRateTransportationMode,
    TripType,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_schema import BaseSchema


class BaseSeaFclFreightRate(BaseSchema):
    rate_detail_id: int
    movement_type: SeaFclFreightRateMovementType
    movement_via_location_id: int | None = None
    movement_via_location_ids: list[int] | None = None
    origin_location_id: int
    origin_transportation_mode1: SeaFclFreightRateTransportationMode | None = None
    origin_leg1_location_id: int | None = None
    origin_transportation_mode2: SeaFclFreightRateTransportationMode | None = None
    origin_main_port_id: int

    destination_main_port_id: int
    destination_transportation_mode1: SeaFclFreightRateTransportationMode | None = None
    destination_leg1_location_id: int | None = None
    destination_transportation_mode2: SeaFclFreightRateTransportationMode | None = None
    destination_location_id: int
    origin_trip_type_mode1: TripType | None = None
    origin_trip_type_mode2: TripType | None = None
    destination_trip_type_mode1: TripType | None = None
    destination_trip_type_mode2: TripType | None = None
    operator_id: int
    commodity_id: int
    container_id: int
    container_type: str
    trade_type: TradeType
    rate_source_id: str | None = None

    def validate_transportation_modes(self):
        if self.origin_location_id != self.origin_main_port_id:
            if self.origin_leg1_location_id is None and not self.origin_transportation_mode1:
                error_message = (
                    "Origin transportation mode must be specified if origin location is not the main port"
                )

                raise AppValidationError(details={"origin_transportation_mode1": error_message})

            if self.origin_leg1_location_id:
                error_message = "Origin transportation mode must be specified if leg is provided"

                if self.origin_transportation_mode1 is None:
                    raise AppValidationError(details={"origin_transportation_mode1": error_message})

                if self.origin_transportation_mode2 is None:
                    raise AppValidationError(details={"origin_transportation_mode2": error_message})

        if self.destination_location_id != self.destination_main_port_id:
            if self.destination_leg1_location_id is None and not self.destination_transportation_mode1:
                error_message = (
                    "Destination transportation mode must be specified if destination location is not the main port"
                )

                raise AppValidationError(details={"destination_transportation_mode1": error_message})

            if self.destination_leg1_location_id:
                error_message = "Destination transportation mode must be specified if leg is provided"

                if self.destination_transportation_mode1 is None:
                    raise AppValidationError(details={"destination_transportation_mode1": error_message})

                if self.destination_transportation_mode2 is None:
                    raise AppValidationError(details={"destination_transportation_mode2": error_message})

        return self


class SeaFclFreightRateCreate(BaseSeaFclFreightRate):
    state: SeaFclFreightRateState = SeaFclFreightRateState.DRAFT


class SeaFclFreightRateRead(BaseSeaFclFreightRate):
    id: int
    serial_id: int
    state: SeaFclFreightRateState
    current_version_id: int | None = None


class SeaFclFreightRateReadSummary(BaseSchema):
    id: int
    serial_id: int


class SeaFclFreightRateUpdate(BaseSchema):
    movement_type: SeaFclFreightRateMovementType | None = None
    movement_via_location_id: int | None = None
    movement_via_location_ids: list[int] | None = None
    # origin locations
    origin_location_id: int | None = None
    origin_transportation_mode1: SeaFclFreightRateTransportationMode | None = None
    origin_leg1_location_id: int | None = None
    origin_transportation_mode2: SeaFclFreightRateTransportationMode | None = None
    origin_main_port_id: int | None = None
    origin_trip_type_mode1: TripType | None = None
    origin_trip_type_mode2: TripType | None = None
    destination_main_port_id: int | None = None
    destination_trip_type_mode1: TripType | None = None
    destination_trip_type_mode2: TripType | None = None
    destination_transportation_mode1: SeaFclFreightRateTransportationMode | None = None
    destination_leg1_location_id: int | None = None
    destination_transportation_mode2: SeaFclFreightRateTransportationMode | None = None
    destination_location_id: int | None = None
    rate_source_id: str | None = None
    operator_id: int | None = None
    commodity_id: int | None = None
    container_id: int | None = None
    container_type: str | None = None
    trade_type: TradeType | None = None


class SeaFclFreightRateUpdateState(BaseSchema):
    state: SeaFclFreightRateState
    id: int | None = None

