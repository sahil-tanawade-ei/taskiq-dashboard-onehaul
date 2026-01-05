from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.book_sea_fcl_freight_checkout import (
    BookSeaFclFreightCheckoutRequest,
)


class BookCheckoutRequest(BaseSchema):
    reference_id: str
    service_checkout_id: int | None = None
    sea_fcl_freight_attributes: BookSeaFclFreightCheckoutRequest | None = None



class BookCheckoutResponse(BaseSchema):
    reference_id: str
    success: bool
    message: str = "Booked Request Placed Successfully."
