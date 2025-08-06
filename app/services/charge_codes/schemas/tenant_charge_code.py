from app.extensions.base_schema import BaseSchema
from app.constants.enums.charge_code_enums import TenantChargeCodeServiceState, ApplicableUnitTypes, \
    ChargeCodeApplicability, TenantChargeCodeState
from app.services.charge_codes.schemas.tenant_charge_code_service import TenantChargeCodeServiceRead


class BaseTenantChargeCode(BaseSchema):
    name: str
    description: str
    code: str
    applicable_units: list[ApplicableUnitTypes]
    default_unit: ApplicableUnitTypes
    calculation_detail: str | None = None
    applied_at: ChargeCodeApplicability | None = None
    utility_charge_code_id: int | None = None


class TenantChargeCodeCreate(BaseTenantChargeCode):
    state: TenantChargeCodeState = TenantChargeCodeState.ACTIVE.value


class TenantChargeCodeUpdate(BaseTenantChargeCode):
    id: int
    state: TenantChargeCodeState | None = None


class TenantChargeCodeRead(BaseTenantChargeCode):
    id: int
    state: TenantChargeCodeState
    services: list[TenantChargeCodeServiceRead] | None = None
