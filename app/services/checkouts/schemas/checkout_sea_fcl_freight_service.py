from app.constants.enums.checkout_enums import CheckoutSeaFclFreightState
from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_service_charge import (
    CheckoutServiceChargeReadWithChargeDetail,
)


class BaseCheckoutSeaFclFreightService(BaseSchema):
    checkout_id: int
    container_type: str
    container_count: int
    container_size: str
    commodity_id: int
    origin_location_id: int
    destination_location_id: int
    movement_type: SeaFclFreightRateMovementType | None = None
    movement_via_location_ids: list[int] | None = None
    operator_id: int
    service_provider_id: int
    origin_free_days: dict | None = None
    destination_free_days: dict | None = None
    is_primary: bool = False
    cargo_weight: float | None = 0.0


class CheckoutSeaFclFreightServiceCreate(BaseCheckoutSeaFclFreightService):
    state: CheckoutSeaFclFreightState = CheckoutSeaFclFreightState.ACTIVE


class CheckoutSeaFclFreightServiceRead(BaseCheckoutSeaFclFreightService):
    id: int
    state: CheckoutSeaFclFreightState

class CheckoutSeaFclFreightServiceWithChargesRead(CheckoutSeaFclFreightServiceRead):
    charges: list[CheckoutServiceChargeReadWithChargeDetail] = []
