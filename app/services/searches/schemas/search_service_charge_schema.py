from __future__ import annotations

from datetime import datetime

from pydantic_core.core_schema import computed_field

from app.constants.enums.search_enums import SearchState
from app.extensions.base_schema import BaseSchema


class SearchServicesChargeBase(BaseSchema):
    service_id: int
    service_type: str

    charge_code: str | None = None
    charge_code_id: int | None = None

    buy_price_currency: str | None = None
    buy_price: float | None = None

    base_margin: float | None = None
    base_margin_currency: str | None = None

    general_margin: float | None = None
    general_margin_currency: str | None = None

    demand_margin: float | None = None
    demand_margin_currency: str | None = None

    unit_price: float | None = None
    total_price: float | None = None
    quantity: int | None = None

    unit: str | None = None

    exchange_rate_delta_amount: float | None = None

    included_charge_ids: list[int] | None = None

    state: SearchState | None = None


class SearchServicesChargeCreate(SearchServicesChargeBase):
    """Schema for creating a SearchServicesCharge."""
    pass





class SearchServicesChargeUpdate(BaseSchema):
    """Schema for updating a SearchServicesCharge (all fields optional)."""
    service_id: int | None = None
    service_type: str | None = None

    charge_code: str | None = None
    charge_code_id: int | None = None

    currency: str | None = None
    unit: str | None = None
    value: float | None = None

    included_charge_ids: list[int] | None = None

    state: SearchState | None = None


class SearchServicesChargeRead(SearchServicesChargeBase):
    id: int
    service_id: int

    created_at: datetime | None = None
    updated_at: datetime | None = None


class SearchServicesChargeTemp(SearchServicesChargeRead):
    id: int | None = None
    service_id: int | None = None
    amount_in_base_currency_default_rate: float | None = None
    amount_in_buy_currency_default_rate: float | None = None
    container_size: str | None = None
