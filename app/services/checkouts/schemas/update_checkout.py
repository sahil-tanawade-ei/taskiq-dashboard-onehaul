from datetime import datetime

from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout import CheckoutUpdate
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service_commodity import \
    CheckoutSeaFclFreightServiceCommodityCreate


class RequestFclFreightAttributes(BaseSchema):
    remarks: str | None = None
    preferred_sailing_date: str | None = None
    container_commodity_mappings: list[CheckoutSeaFclFreightServiceCommodityCreate] | None = None


class UpdateCheckoutRequest(CheckoutUpdate):
    reference_id: str
    service_checkout_id: int | None = None
    sea_fcl_freight_attribute: RequestFclFreightAttributes | None = None


class UpdateCheckoutResponse(BaseSchema):
    reference_id: str
