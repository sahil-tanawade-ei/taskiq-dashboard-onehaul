from __future__ import annotations

from datetime import datetime

from app.constants.enums.rms_enums import SeaFclFreightRateValidityBasis
from app.extensions.base_schema import BaseSchema


class SearchSeaFclFreightRateCardBase(BaseSchema):
    search_id: int
    requirement_id: int
    transit_time: int | None = None
    validity_start_date: datetime
    validity_end_date: datetime
    validity_basis: SeaFclFreightRateValidityBasis

class SearchSeaFclFreightRateCardCreate(SearchSeaFclFreightRateCardBase):
    pass


class SearchSeaFclFreightRateCardUpdate(BaseSchema):
    search_id: int | None = None
    requirement_id: int | None = None
    transit_time: int | None = None


class SearchSeaFclFreightRateCardRead(SearchSeaFclFreightRateCardBase):
    id: int
    created_at: datetime
    updated_at: datetime
