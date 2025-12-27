from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_haulage_fcl_freight_service import CheckoutHaulageFclFreightServiceCreate
from app.services.checkouts.schemas.create_checkout_service_charge import CreateCheckoutServiceChargeRequest


class CreateCheckoutHaulageFclFreightServiceRequest(CheckoutHaulageFclFreightServiceCreate):
    charges: list[CreateCheckoutServiceChargeRequest] = []


class CreateCheckoutHaulageFclFreightServiceResponse(BaseSchema):
    checkout_haulage_fcl_freight_service_id: int
