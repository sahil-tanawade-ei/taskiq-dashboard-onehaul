from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_route import CheckoutRouteCreate


class CreateCheckoutRouteRequest(CheckoutRouteCreate):
    pass


class CreateCheckoutRouteResponse(BaseSchema):
    checkout_route_id: int
