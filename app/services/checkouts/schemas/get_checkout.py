from uuid import UUID

from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout import CheckoutRead


class GetCheckoutRequest(BaseSchema):
    reference_id: UUID


class GetCheckoutResponse(CheckoutRead):
    pass
