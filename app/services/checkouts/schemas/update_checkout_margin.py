from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.update_checkout_sea_fcl_freight_margin import (
    UpdateCheckoutSeaFclFreightMarginRequest,
)


class UpdateCheckoutMarginRequest(BaseSchema):
    reference_id: str
    sea_fcl_freight_margin: UpdateCheckoutSeaFclFreightMarginRequest | None = None


class UpdateCheckoutMarginResponse(BaseSchema):
    reference_id: str
