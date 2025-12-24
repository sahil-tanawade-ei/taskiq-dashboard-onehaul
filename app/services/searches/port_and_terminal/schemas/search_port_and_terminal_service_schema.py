from __future__ import annotations

from datetime import datetime

from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability

from app.constants.enums.search_port_and_terminal_charges import SearchPortAndTerminalChargesState
from app.extensions.base_schema import BaseSchema


class SearchPortAndTerminalChargesServiceBase(BaseSchema):
    """Base schema for SearchPortAndTerminalChargesService shared fields."""
    location_id: int | None = None
    primary_service_id: int | None = None
    primary_service_type: str | None = None

    total_amount: float | None = None
    total_amount_currency: str | None = None

    is_primary_service: bool | None = None
    applicability: ChargeCodeApplicability | None = None
    all_services_total_amount: float | None = None
    all_services_total_amount_currency: str | None = None
    included_in_primary_service: bool | None = False

    state: str | None = None


class SearchPortAndTerminalChargesServiceCreate(SearchPortAndTerminalChargesServiceBase):
    state: SearchPortAndTerminalChargesState | None = SearchPortAndTerminalChargesState.ACTIVE


class SearchPortAndTerminalChargesServiceUpdate(BaseSchema):
    """Schema used when updating a SearchPortAndTerminalChargesService (all fields optional)."""
    location_id: int | None = None
    primary_service_id: int | None = None
    primary_service_type: str | None = None

    total_amount: float | None = None
    total_amount_currency: str | None = None

    is_primary_service: bool | None = None

    all_services_total_amount: float | None = None
    all_services_total_amount_currency: str | None = None

    state: str | None = None


class SearchPortAndTerminalChargesServiceRead(SearchPortAndTerminalChargesServiceBase):
    id: int

    created_at: datetime | None = None
    updated_at: datetime | None = None
