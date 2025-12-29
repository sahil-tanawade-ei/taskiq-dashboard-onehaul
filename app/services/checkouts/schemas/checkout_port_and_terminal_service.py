from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutPortAndTerminalServiceState
from app.constants.enums.rms_enums import SeaFclFreightRateServiceApplicableAt
from app.extensions.base_schema import BaseSchema


class BaseCheckoutPortAndTerminalService(BaseSchema):
    checkout_id: int
    location_id: int
    operator_id: int
    service_provider_id: int
    is_primary: bool = False
    primary_service_type: ServiceType | None = None
    primary_service_id: int | None = None
    applicability: SeaFclFreightRateServiceApplicableAt | None = None


class CheckoutPortAndTerminalServiceCreate(BaseCheckoutPortAndTerminalService):
    state: CheckoutPortAndTerminalServiceState = CheckoutPortAndTerminalServiceState.ACTIVE


class CheckoutPortAndTerminalServiceRead(BaseCheckoutPortAndTerminalService):
    id: int
    state: CheckoutPortAndTerminalServiceState
