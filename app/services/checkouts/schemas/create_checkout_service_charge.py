from app.extensions.base_schema import BaseSchema
from app.services.checkouts.models.checkout_service_charge import CheckoutServiceCharge
from app.services.checkouts.schemas.checkout_service_charge import CheckoutServiceChargeCreate


class CreateCheckoutServiceChargeRequest(CheckoutServiceChargeCreate):
    pass


class CreateCheckoutServiceChargeResponse(BaseSchema):
    checkout_service_charge_id: int
