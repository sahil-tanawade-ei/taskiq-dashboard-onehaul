from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_port_and_terminal_service import CheckoutPortAndTerminalServiceCreate


class CreateCheckoutPortAndTerminalServiceRequest(CheckoutPortAndTerminalServiceCreate):
    pass


class CreateCheckoutPortAndTerminalServiceResponse(BaseSchema):
    checkout_port_and_terminal_service_id: int
