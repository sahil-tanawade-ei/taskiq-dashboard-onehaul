from utility_app.constants.enums.charge_code_enums import ApplicableUnitTypes, ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType, TradeType

from app.constants.enums.charge_code_enums import TenantChargeCodeState
from app.extensions.base_schema import BaseSchema


class CreateTenantChargeCodeRequest(BaseSchema):
    name: str
    description: str
    code: str
    applicable_units: list[ApplicableUnitTypes]
    default_unit: ApplicableUnitTypes
    calculation_detail: str | None = None
    applied_at: ChargeCodeApplicability | None = None
    utility_charge_code_id: int | None = None
    state: TenantChargeCodeState = TenantChargeCodeState.ACTIVE

class CreateTenantChargeCodeResponse(CreateTenantChargeCodeRequest):
    id: int