from datetime import datetime

from pydantic import field_validator, model_validator

from app.constants.enums.rms_enums import (
    SeaFclFreightRateFreeDaysType,
    SeaFclFreightRateValidityBasis,
    SeaFclFreightRateVersionState,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_schema import BaseSchema
from app.services.users.schemas.update_user import UpdateUserRequestDto
from app.services.users.schemas.user_schema import UserUpdate


# =============================== Base Schemas =================================

class SeaFclFreightRateFreeDays(BaseSchema):
    type: SeaFclFreightRateFreeDaysType
    detention_free_days: int | None = None
    demurrage_free_days: int | None = None
    total_free_days: int | None = None

    @classmethod
    @field_validator("detention_free_days", "demurrage_free_days", "total_free_days", mode="before")
    def validate_free_days(cls, value: int | None) -> int | None:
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


class SeaFclFreightRateVersionValidation(BaseSchema):
    @model_validator(mode="after")
    def validate_dates(self):
        if self.validity_start_date and self.validity_end_date and self.validity_start_date >= self.validity_end_date:
            raise AppValidationError("Validity start date must be before validity end date")
        return self


# =============================== Create Schemas =================================


class SeaFclFreightRateVersionCreate(SeaFclFreightRateVersionValidation):
    sea_fcl_freight_rate_id: int
    version_number: float = 0.1
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None
    state: SeaFclFreightRateVersionState = SeaFclFreightRateVersionState.ACTIVE


# =============================== Read Schemas =================================

class SeaFclFreightRateVersionRead(BaseSchema):
    id: int
    sea_fcl_freight_rate_id: int
    version_number: float
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None
    state: SeaFclFreightRateVersionState


class SeaFclFreightRateVersionValidities(BaseSchema):
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None


# =============================== Update Schemas =================================

class SeaFclFreightRateVersionUpdate(SeaFclFreightRateVersionValidation):
    id: int
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None
