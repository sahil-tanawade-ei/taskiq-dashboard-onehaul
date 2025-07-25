from utility_app.constants.enums.charge_code_enums import ApplicableUnitTypes
from utility_app.constants.enums.global_enums import ServiceType, TradeType

from app.extensions.base_schema import BaseSchema


class CreateTenantChargeCodeRequest(BaseSchema):
    name: str
    description: str
    code: str
    service_type: ServiceType
    applicable_units: list[ApplicableUnitTypes]
    default_unit: ApplicableUnitTypes
    is_mandatory: bool = False
    trade_type: TradeType = TradeType.EXPORT
    incoterm: str | None = None
    utility_charge_code_id: int | None = None


class CreateTenantChargeCodeResponse(BaseSchema):
    id: int
    name: str
    code: str
    service_type: ServiceType
