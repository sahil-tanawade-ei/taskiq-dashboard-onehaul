from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_service_charge import CheckoutServiceChargeCreateWithoutCheckoutId


class AddChargesToCheckoutRequest(BaseSchema):
    checkout_id: int
    charges: list[CheckoutServiceChargeCreateWithoutCheckoutId] = []

class AddChargesToCheckoutResponse(BaseSchema):
    success: bool
    message: str | None = None
