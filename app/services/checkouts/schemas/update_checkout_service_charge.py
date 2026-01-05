from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_service_charge import CheckoutServiceChargeUpdate


class UpdateCheckoutServiceChargeRequest(CheckoutServiceChargeUpdate):
    id: int


class UpdateCheckoutServiceChargeResponse(BaseSchema):
    id: int
