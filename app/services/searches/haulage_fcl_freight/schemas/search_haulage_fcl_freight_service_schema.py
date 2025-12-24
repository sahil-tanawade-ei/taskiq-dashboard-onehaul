from __future__ import annotations

from datetime import datetime

from app.extensions.base_schema import BaseSchema


class SearchHaulageFclFreightServiceBase(BaseSchema):
    origin_location_id: int | None = None
    destination_location_id: int | None = None

    primary_service_id: int | None = None
    primary_service_type: str | None = None

    transportation_leg: int | None = None
    applicability: str | None = None

    total_amount: float | None = None
    total_amount_currency: str | None = None

    is_primary_service: bool | None = None

    all_services_total_amount: float | None = None
    all_services_total_amount_currency: str | None = None

    state: str | None = None


class SearchHaulageFclFreightServiceCreate(SearchHaulageFclFreightServiceBase):
    pass


class SearchHaulageFclFreightServiceUpdate(SearchHaulageFclFreightServiceBase):
    pass


class SearchHaulageFclFreightServiceRead(SearchHaulageFclFreightServiceBase):
    id: int

    created_at: datetime | None = None
    updated_at: datetime | None = None
