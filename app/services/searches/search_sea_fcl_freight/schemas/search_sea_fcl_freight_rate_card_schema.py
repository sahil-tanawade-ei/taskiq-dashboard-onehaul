from __future__ import annotations

from datetime import datetime

from app.constants.enums.rms_enums import SeaFclFreightRateValidityBasis
from app.constants.enums.search_sea_fcl_freight import SearchSeaFclFreightCardsState
from app.extensions.base_schema import BaseSchema


class ExchangeRateConversions(BaseSchema):
    conversions: dict[str, float] | None = None


class SearchSeaFclFreightRateCardBase(BaseSchema):
    search_id: int
    requirement_id: int
    transit_time: int | None = None
    validity_start_date: datetime
    validity_end_date: datetime
    validity_basis: SeaFclFreightRateValidityBasis
    exchange_rates: dict | None = {}
    operator_id: int | None = None
    total_landed_cost: float | None = 0


class SearchSeaFclFreightRateCardCreate(SearchSeaFclFreightRateCardBase):
    state: SearchSeaFclFreightCardsState | None = SearchSeaFclFreightCardsState.ACTIVE


class SearchSeaFclFreightRateCardUpdate(SearchSeaFclFreightRateCardBase):
    id: int
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    search_id: int | None = None
    requirement_id: int | None = None
    transit_time: int | None = None
    state: SearchSeaFclFreightCardsState | None = None


class SearchSeaFclFreightRateCardRead(SearchSeaFclFreightRateCardBase):
    id: int
    state: SearchSeaFclFreightCardsState
