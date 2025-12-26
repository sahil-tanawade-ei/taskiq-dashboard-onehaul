from app.constants.enums.checkout_enums import CheckoutHaulageFclFreightServiceState
from app.extensions.base_schema import BaseSchema


class BaseCheckoutHaulageFclFreightService(BaseSchema):
    id: int
    checkout_id: int
    origin_location_id: int
    destination_location_id: int
    operator_id: int
    service_provider_id: int
    is_primary: bool = False


class CheckoutHaulageFclFreightServiceCreate(BaseCheckoutHaulageFclFreightService):
    state: CheckoutHaulageFclFreightServiceState = CheckoutHaulageFclFreightServiceState.ACTIVE


class CheckoutHaulageFclFreightServiceRead(BaseCheckoutHaulageFclFreightService):
    id: int
    state: CheckoutHaulageFclFreightServiceState
