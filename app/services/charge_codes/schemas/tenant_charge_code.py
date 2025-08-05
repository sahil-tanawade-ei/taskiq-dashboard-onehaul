from pydantic import Field
from utility_app.constants.enums.charge_code_enums import ApplicableUnitTypes, ChargeCodeState
from utility_app.constants.enums.global_enums import ServiceType, TradeType

from app.extensions.base_schema import BaseSchema


class BaseTenantChargeCode(BaseSchema):
    name: str
    description: str
    code: str
    service_type: ServiceType
    applicable_units: list[ApplicableUnitTypes]
    default_unit: ApplicableUnitTypes
    is_mandatory: bool = False
    trade_type: TradeType = TradeType.EXPORT
    incoterm: str = None
    utility_charge_code_id: int | None = None


class TenantChargeCodeCreate(BaseTenantChargeCode):
    state: ChargeCodeState = ChargeCodeState.ACTIVE


class TenantChargeCodeRead(BaseTenantChargeCode):
    id: int
    state: ChargeCodeState
    utility_charge_code_id: int = Field(default=None, exclude=True)


class TenantChargeCodeReadSummary(BaseSchema):
    id: int
    name: str
    code: str = Field(..., alias='charge_code')
