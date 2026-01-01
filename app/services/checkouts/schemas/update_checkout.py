from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout import CheckoutUpdate


class UpdateCheckoutRequest(CheckoutUpdate):
    reference_id: str


class UpdateCheckoutResponse(BaseSchema):
    reference_id: str
