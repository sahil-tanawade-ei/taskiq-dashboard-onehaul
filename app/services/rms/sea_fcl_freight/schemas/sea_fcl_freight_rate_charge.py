import uuid

from pydantic import Field
from utility_app.constants.enums.charge_code_enums import ApplicableUnitTypes

from app.constants.enums.rms_enums import SeaFclFreightRateChargeState
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeSummaryRead


class BaseSeaFclFreightRateCharge(BaseSchema):
    sea_fcl_freight_rate_id: int
    sea_fcl_freight_rate_service_id: int
    charge_code_id: int
    currency: str | None = None
    unit: ApplicableUnitTypes | None = None
    value: float | None = None
    is_included: bool | None = None
    included_charge_ids: list[int] | None = Field(default_factory=list)
    included_charges: list[TenantChargeCodeSummaryRead] | None = Field(default_factory=list)
    state: SeaFclFreightRateChargeState | None = None


class SeaFclFreightRateChargeCreate(BaseSeaFclFreightRateCharge):
    charge_code: str
    state: str = SeaFclFreightRateChargeState.ACTIVE
    reference_id: str | None = None


class SeaFclFreightRateChargeRead(BaseSeaFclFreightRateCharge):
    id: int
    charge_code: str
    reference_id: uuid.UUID
    state: SeaFclFreightRateChargeState


class SeaFclFreightRateChargeReadWithCharge(BaseSeaFclFreightRateCharge):
    id: int
    charge_code: str
    reference_id: uuid.UUID
    state: SeaFclFreightRateChargeState
    tenant_charge_code: TenantChargeCodeSummaryRead | None = None
