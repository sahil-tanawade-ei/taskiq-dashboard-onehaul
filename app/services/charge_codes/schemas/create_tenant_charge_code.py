from utility_app.constants.enums.charge_code_enums import (
    ApplicableUnitTypes,
    ChargeCodeApplicability,
)

from app.constants.enums.charge_code_enums import TenantChargeCodeState
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeCreate, TenantChargeCodeRead


class CreateTenantChargeCodeRequest(TenantChargeCodeCreate):
    state: TenantChargeCodeState = TenantChargeCodeState.ACTIVE

class CreateTenantChargeCodeResponse(TenantChargeCodeRead):
    id: int