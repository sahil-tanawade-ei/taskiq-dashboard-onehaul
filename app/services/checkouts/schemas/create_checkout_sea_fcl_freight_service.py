from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service import CheckoutSeaFclFreightServiceCreate


class CreateCheckoutSeaFclFreightServiceRequest(CheckoutSeaFclFreightServiceCreate):
    pass


class CreateCheckoutSeaFclFreightServiceResponse(BaseSchema):
    checkout_sea_fcl_freight_service_id: int
