from __future__ import annotations

from datetime import datetime
from typing import Any

from utility_app.constants.enums.global_enums import ServiceTerm

from app.constants.enums.search_enums import SearchSeaFclFreightRequirementState
from app.extensions.base_schema import BaseSchema


class SearchSeaFclFreightRequirementBase(BaseSchema):
    search_id: int
    service_term: ServiceTerm

    # Origin fields
    origin_location_id: int | None = None
    origin_leg1_location_id: int | None = None
    origin_main_port_id: int | None = None

    # Destination fields
    destination_main_port_id: int | None = None
    destination_leg1_location_id: int | None = None
    destination_location_id: int | None = None

    commodity_id: int | None = None

    containers_attributes: list[Any] | dict[str, Any] | None = None

    state: SearchSeaFclFreightRequirementState | None = None
    validity_start: datetime | None = None
    validity_end: datetime | None = None


class SearchSeaFclFreightRequirementCreate(SearchSeaFclFreightRequirementBase):
    pass


class SearchSeaFclFreightRequirementUpdate(SearchSeaFclFreightRequirementBase):
    service_term: str | None = None

    origin_location_id: int | None = None
    origin_leg1_location_id: int | None = None
    origin_main_port_id: int | None = None

    destination_main_port_id: int | None = None
    destination_leg1_location_id: int | None = None
    destination_location_id: int | None = None

    commodity_id: int | None = None

    containers_attributes: list[Any] | dict[str, Any] | None = None

    state: SearchSeaFclFreightRequirementState | None = None

    validity_start: datetime | None = None
    validity_end: datetime | None = None


class SearchSeaFclFreightRequirementRead(SearchSeaFclFreightRequirementBase):
    id: int
    search_id: int

    created_at: datetime | None = None
    updated_at: datetime | None = None
