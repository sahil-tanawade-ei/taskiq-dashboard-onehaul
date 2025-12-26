from app.constants.enums.checkout_enums import CheckoutPortAndTerminalServiceState
from app.extensions.base_schema import BaseSchema


class BaseCheckoutPortAndTerminalService(BaseSchema):
    id: int
    checkout_id: int
    location_id: int
    operator_id: int
    service_provider_id: int
    is_primary: bool = False


class CheckoutPortAndTerminalServiceCreate(BaseCheckoutPortAndTerminalService):
    state: CheckoutPortAndTerminalServiceState = CheckoutPortAndTerminalServiceState.ACTIVE


class CheckoutPortAndTerminalServiceRead(BaseCheckoutPortAndTerminalService):
    id: int
    state: CheckoutPortAndTerminalServiceState
