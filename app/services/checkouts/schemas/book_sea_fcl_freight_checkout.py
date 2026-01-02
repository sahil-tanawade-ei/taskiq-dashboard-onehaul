from datetime import date

from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.book_checkout import RequestBookCheckoutMailAttributes
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service_commodity import \
    CheckoutSeaFclFreightServiceCommodityCreate


class BookSeaFclFreightCheckoutRequest(BaseSchema):
    reference_id: str
    mail_attributes: RequestBookCheckoutMailAttributes

class BookSeaFclFreightCheckoutResponse(BaseSchema):
    reference_id: str
    status: str