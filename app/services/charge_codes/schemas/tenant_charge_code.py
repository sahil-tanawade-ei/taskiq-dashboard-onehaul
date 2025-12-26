from datetime import datetime

from pydantic import field_validator

from app.constants.enums.charge_code_enums import (
    ApplicableUnitTypes,
    TenantChargeCodeState,
)
from app.extensions.base_schema import BaseSchema


class BaseTenantChargeCode(BaseSchema):
    name: str
    description: str
    code: str
    applicable_units: list[ApplicableUnitTypes]
    default_unit: ApplicableUnitTypes
    utility_charge_code_id: int | None = None
    tags: list[str] | None = None
    charge_category: str | None = None
    tenant_entity_ids: list[int] | None = None
    alternate_short_codes: list[str] | None = None
    created_by_id: int | None = None
    default_currency: str | None = None

    @field_validator("code", mode="before")
    def _uppercase_code(cls, v):
        if v is None:
            return v
        if isinstance(v, str):
            return v.upper()
        try:
            return str(v).upper()
        except Exception:
            return v


class TenantChargeCodeCreate(BaseTenantChargeCode):
    state: TenantChargeCodeState = TenantChargeCodeState.ACTIVE


class TenantChargeCodeUpdate(BaseSchema):
    id: int
    name: str | None = None
    description: str | None = None
    code: str | None = None
    applicable_units: list[ApplicableUnitTypes] | None = None
    default_unit: ApplicableUnitTypes | None = None
    utility_charge_code_id: int | None = None
    tags: list[str] | None = None
    charge_category: str | None = None
    tenant_entity_ids: list[int] | None = None
    alternate_short_codes: list[str] | None = None
    state: TenantChargeCodeState | None = None
    default_currency: str | None = None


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
    created_at: datetime
    updated_at: datetime
    state: TenantChargeCodeState
    tenant_entity_ids: list[int] | None = None
