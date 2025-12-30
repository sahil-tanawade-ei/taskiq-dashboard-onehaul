from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_service_charge import CheckoutServiceChargeCreateWithoutCheckoutId


class AddChargesToCheckoutRequest(BaseSchema):
    reference_id: str
    charges: list[CheckoutServiceChargeCreateWithoutCheckoutId] = []

class AddChargesToCheckoutResponse(BaseSchema):
    success: bool
    message: str | None = None
