from datetime import date

from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service_commodity import (
    CheckoutSeaFclFreightServiceCommodityCreate,
)
from app.services.checkouts.schemas.share_checkout import CheckoutSharePriceBreakdownViews


class RequestSeaFclFreightCheckoutMailAttributes(BaseSchema):
    to_email: str
    cc_emails: list[str] | None = None
    bcc_emails: list[str] | None = None
    mail_subject: str | None = None
    price_breakdown_view: CheckoutSharePriceBreakdownViews = CheckoutSharePriceBreakdownViews.LINE_ITEM_BREAKDOWN


class BookSeaFclFreightCheckoutRequest(BaseSchema):
    service_checkout_id: int
    remarks: str | None = None
    preferred_sailing_date: date | None = None
    container_commodity_mappings: list[CheckoutSeaFclFreightServiceCommodityCreate] | None = None
    mail_attributes: RequestSeaFclFreightCheckoutMailAttributes


class BookSeaFclFreightCheckoutResponse(BaseSchema):
    reference_id: str
    status: str
