from datetime import datetime

from pydantic import field_validator, model_validator
from utility_app.constants.enums.global_enums import TradeType

from app.constants.enums.rms_enums import SeaFclFreightRateMovementType, SeaFclFreightRatePaymentTerm, \
    SeaFclFreightRateValidityBasis, SeaFclFreightRateFreeDaysType, SeaFclFreightRateState, \
    SeaFclFreightRateTransportationMode
from app.core.error_handler import AppValidationError
from app.extensions.base_schema import BaseSchema

from pydantic import BaseModel, field_validator, model_validator
from typing import Optional


class SeaFclFreightRateFreeDays(BaseModel):
    type: SeaFclFreightRateFreeDaysType
    detention_free_days: int | None = None
    demurrage_free_days: int | None = None
    total_free_days: int | None = None

    @classmethod
    @field_validator("detention_free_days", "demurrage_free_days", "total_free_days", mode="before")
    def validate_free_days(cls, value: Optional[int]) -> Optional[int]:
        if value is not None and value < 0:
            raise AppValidationError("Free days cannot be negative")
        return value

    @model_validator(mode="after")
    def validate_consistency(self) -> "SeaFclFreightRateFreeDays":
        if self.type == SeaFclFreightRateFreeDaysType.SPLIT:
            if self.detention_free_days is None or self.demurrage_free_days is None:
                raise AppValidationError("Both detention and demurrage free days must be provided for split type")
            if self.total_free_days is not None:
                raise AppValidationError("Total free days should not be provided for split type")
        elif self.type == SeaFclFreightRateFreeDaysType.COMBINED:
            if self.total_free_days is None:
                raise AppValidationError("Total free days must be provided for combined type")
            if self.detention_free_days is not None or self.demurrage_free_days is not None:
                raise AppValidationError("Detention and demurrage free days should not be provided for combined type")
        return self


class BaseSeaFclFreightRate(BaseSchema):
    rate_detail_id: int
    movement_type: SeaFclFreightRateMovementType
    movement_via_location_id: str | None = None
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
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    payment_term: SeaFclFreightRatePaymentTerm
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None

    @model_validator(mode="after")
    def validate_validity(self):
        if self.validity_start_date and self.validity_end_date:
            if self.validity_start_date >= self.validity_end_date:
                raise AppValidationError("Validity start date must be before validity end date")
        return self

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


class SeaFclFreightRateCreate(BaseSeaFclFreightRate):
    version_number: float = 0.1
    state: SeaFclFreightRateState = SeaFclFreightRateState.DRAFT


class SeaFclFreightRateRead(BaseSeaFclFreightRate):
    id: int
    version_number: float
    serial_id: int
    state: SeaFclFreightRateState
