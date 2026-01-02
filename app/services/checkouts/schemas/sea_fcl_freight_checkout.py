from datetime import date

from app.constants.enums.checkout_enums import SeaFclFreightCheckoutState
from app.extensions.base_schema import BaseSchema


class BaseSeaFclFreightCheckout(BaseSchema):
    checkout_id: int
    preferred_sailing_date: date | None = None
    remarks: str | None = None


class SeaFclFreightCheckoutCreate(BaseSeaFclFreightCheckout):
    state: SeaFclFreightCheckoutState = SeaFclFreightCheckoutState.ACTIVE


class SeaFclFreightCheckoutUpdate(BaseSchema):
    preferred_sailing_date: date | None = None
    remarks: str | None = None
    state: SeaFclFreightCheckoutState | None = None


class SeaFclFreightCheckoutRead(BaseSeaFclFreightCheckout):
    id: int
    state: SeaFclFreightCheckoutState
