import uuid

from app.constants.enums.rms_enums import SeaFclFreightRateChargeState
from app.extensions.base_schema import BaseSchema


class SeaFclFreightRateChargeCreate(BaseSchema):
    sea_fcl_freight_rate_id: int
    sea_fcl_freight_rate_service_id: int
    charge_code: str
    charge_code_id: int
    currency_id: int
    unit: str
    value: int
    included_charge_ids: list[int] | None = None
    state: str = SeaFclFreightRateChargeState.ACTIVE
    reference_id: str | None = None


class SeaFclFreightRateChargeRead(BaseSchema):
    id: int
    sea_fcl_freight_rate_id: int
    sea_fcl_freight_rate_service_id: int
    charge_code: str
    charge_code_id: int
    currency_id: int
    unit: str
    value: int
    included_charge_ids: list[int] | None = None
    reference_id: uuid.UUID
    state: SeaFclFreightRateChargeState
