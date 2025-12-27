from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_port_and_terminal_service import CheckoutPortAndTerminalServiceCreate
from app.services.checkouts.schemas.create_checkout_service_charge import CreateCheckoutServiceChargeRequest


class CreateCheckoutPortAndTerminalServiceRequest(CheckoutPortAndTerminalServiceCreate):
    charges: list[CreateCheckoutServiceChargeRequest] = []


class CreateCheckoutPortAndTerminalServiceResponse(BaseSchema):
    checkout_port_and_terminal_service_id: int
