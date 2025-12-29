from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutServiceChargeState
from app.extensions.base_schema import BaseSchema


class BaseCheckoutServiceCharge(BaseSchema):
    checkout_id: int
    service_type: ServiceType | None = None
    service_id: int | None = None
    charge_code: str
    includes_charge_codes: list[str] = []
    currency: str
    unit: str
    value: float = 0.0


class CheckoutServiceChargeCreate(BaseCheckoutServiceCharge):
    state: CheckoutServiceChargeState = CheckoutServiceChargeState.ACTIVE


class CheckoutServiceChargeRead(BaseCheckoutServiceCharge):
    id: int
    state: CheckoutServiceChargeState

class CheckoutServiceChargeReadSummary(BaseSchema):
    service_type: ServiceType | None = None
    charge_code: str
    currency: str
    unit: str
    value: float = 0.0
