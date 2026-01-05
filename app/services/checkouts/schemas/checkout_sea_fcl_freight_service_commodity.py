from app.constants.enums.checkout_enums import CheckoutSeaFclFreightServiceCommodityState
from app.extensions.base_schema import BaseSchema


class BaseCheckoutSeaFclFreightServiceCommodity(BaseSchema):
    checkout_id: int | None = None
    sea_fcl_freight_checkout_id: int | None = None
    checkout_sea_fcl_freight_service_id: int
    commodity_id: int
    container_count: int = 0


class CheckoutSeaFclFreightServiceCommodityCreate(BaseCheckoutSeaFclFreightServiceCommodity):
    state: CheckoutSeaFclFreightServiceCommodityState = CheckoutSeaFclFreightServiceCommodityState.ACTIVE


class CheckoutSeaFclFreightServiceCommodityRead(BaseCheckoutSeaFclFreightServiceCommodity):
    id: int
    state: CheckoutSeaFclFreightServiceCommodityState
