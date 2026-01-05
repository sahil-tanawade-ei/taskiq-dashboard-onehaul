from __future__ import annotations

from datetime import datetime

from pydantic import computed_field, Field

from app.constants.enums.searches_enums import SearchState
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead


class SearchServicesChargeBase(BaseSchema):
    service_id: int
    service_type: str

    charge_code: str | None = None
    charge_code_id: int | None = None

    buy_price_currency: str | None = None
    buy_price: float | None = None

    base_margin: float | None = None
    base_margin_currency: str | None = None
    base_price: float | None = None

    general_margin: float | None = None
    general_margin_currency: str | None = None
    standard_sell_price: float | None = None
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
    charge_detail: TenantChargeCodeRead | None = Field(default=None, exclude=True)
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @computed_field()
    def charge_name(self) -> str:
        if not self.charge_detail:
            return ""
        return self.charge_detail.name

class SearchServicesChargeTemp(SearchServicesChargeRead):
    id: int | None = None
    service_id: int | None = None
    amount_in_buy_currency_rate: float | None = None
    container_size: str | None = None
