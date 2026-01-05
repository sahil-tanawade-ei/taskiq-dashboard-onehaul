
from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.share_checkout import CheckoutSharePriceBreakdownViews


class RequestSeaFclFreightCheckoutMailAttributes(BaseSchema):
    to_email: str
    cc_emails: list[str] | None = None
    bcc_emails: list[str] | None = None
    mail_subject: str | None = None
    price_breakdown_view: CheckoutSharePriceBreakdownViews = CheckoutSharePriceBreakdownViews.LINE_ITEM_BREAKDOWN
    notes: str | None = None


class BookSeaFclFreightCheckoutRequest(BaseSchema):
    mail_attributes: RequestSeaFclFreightCheckoutMailAttributes


class BookSeaFclFreightCheckoutResponse(BaseSchema):
    reference_id: str
    status: str
