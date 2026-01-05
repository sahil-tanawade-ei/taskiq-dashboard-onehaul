from datetime import date

from pydantic import field_validator

from app.constants.enums.checkout_enums import SeaFclFreightCheckoutState
from app.extensions.base_schema import BaseSchema


class BaseSeaFclFreightCheckout(BaseSchema):
    checkout_id: int
    preferred_sailing_date: date | None = None
    remarks: str | None = None


class SeaFclFreightCheckoutCreate(BaseSeaFclFreightCheckout):
    state: SeaFclFreightCheckoutState = SeaFclFreightCheckoutState.ACTIVE


class SeaFclFreightCheckoutUpdate(BaseSchema):
    preferred_sailing_date: date | str | None = None
    remarks: str | None = None
    state: SeaFclFreightCheckoutState | None = None

    @field_validator("preferred_sailing_date", mode="before")
    @classmethod
    def parse_sailing_date(cls, v):
        if isinstance(v, str):
            try:
                return date.fromisoformat(v)
            except ValueError:
                raise ValueError("preferred_sailing_date must be in YYYY-MM-DD format")
        return v


class SeaFclFreightCheckoutRead(BaseSeaFclFreightCheckout):
    id: int
    state: SeaFclFreightCheckoutState
