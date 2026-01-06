import enum
from datetime import date, datetime

from app.constants.enums.checkout_enums import CheckoutType
from app.extensions.base_schema import BaseSchema


class CheckoutSharePriceBreakdownViews(enum.Enum):
    LINE_ITEM_BREAKDOWN = "line_item_breakdown"
    SERVICE_LEVEL_BREAKDOWN = "service_level_breakdown"
    IMPORT_EXPORT_LEVEL = "import_export_level"


class CheckoutShareDisplayCostAs(enum.Enum):
    FREIGHT_PER_CONTAINER = "freight_per_container"
    TOTAL_LANDED = "total_landed"


class ShareCheckoutRequest(BaseSchema):
    reference_id: str
    checkout_type: CheckoutType
    expire_at: datetime | str | None = None
    price_breakdown_view: CheckoutSharePriceBreakdownViews = CheckoutSharePriceBreakdownViews.LINE_ITEM_BREAKDOWN
    to_email: str
    cc_emails: list[str] | None = None
    bcc_emails: list[str] | None = None
    mail_subject: str | None = None
    display_cost_as: CheckoutShareDisplayCostAs = CheckoutShareDisplayCostAs.FREIGHT_PER_CONTAINER
    notes: str | None = None


class ShareCheckoutResponse(BaseSchema):
    success: bool
    message: str = "Shared successfully."
