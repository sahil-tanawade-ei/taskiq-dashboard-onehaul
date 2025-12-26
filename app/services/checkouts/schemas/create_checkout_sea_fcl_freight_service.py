from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service import CheckoutSeaFclFreightServiceCreate
from app.services.checkouts.schemas.create_checkout_service_charge import CreateCheckoutServiceChargeRequest


class CreateCheckoutSeaFclFreightServiceRequest(CheckoutSeaFclFreightServiceCreate):
    charges: list[CreateCheckoutServiceChargeRequest] = []


class CreateCheckoutSeaFclFreightServiceResponse(BaseSchema):
    checkout_sea_fcl_freight_service_id: int
