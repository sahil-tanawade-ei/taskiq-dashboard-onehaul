from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_haulage_fcl_freight_service import CheckoutHaulageFclFreightServiceCreate


class CreateCheckoutHaulageFclFreightServiceRequest(CheckoutHaulageFclFreightServiceCreate):
    pass


class CreateCheckoutHaulageFclFreightServiceResponse(BaseSchema):
    checkout_haulage_fcl_freight_service_id: int
