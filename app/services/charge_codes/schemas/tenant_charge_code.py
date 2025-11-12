from app.constants.enums.charge_code_enums import (
    ApplicableUnitTypes,
    ChargeCodeApplicability,
    TenantChargeCodeState,
)
from app.extensions.base_schema import BaseSchema


class BaseTenantChargeCode(BaseSchema):
    name: str
    description: str
    code: str
    applicable_units: list[ApplicableUnitTypes]
    default_unit: ApplicableUnitTypes
    calculation_detail: str | None = None
    applied_at: ChargeCodeApplicability | None = None
    utility_charge_code_id: int | None = None
    tags: list[str] | None = None
    default_currency: str | None = None
    charge_category: str | None = None
    alternate_short_codes: list[str] | None = None


class TenantChargeCodeCreate(BaseTenantChargeCode):
    state: TenantChargeCodeState = TenantChargeCodeState.ACTIVE


class TenantChargeCodeUpdate(BaseTenantChargeCode):
    id: int
    state: TenantChargeCodeState | None = None


class TenantChargeCodeRead(BaseTenantChargeCode):
    id: int
    state: TenantChargeCodeState


class TenantChargeCodeSummaryRead(BaseSchema):
    id: int
    name: str
    description: str
    code: str
    applicable_units: list[ApplicableUnitTypes]
    default_unit: ApplicableUnitTypes
    utility_charge_code_id: int | None = None
    tags: list[str] | None = None
    default_currency: str | None = None
    charge_category: str | None = None
    alternate_short_codes: list[str] | None = None

