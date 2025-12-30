from __future__ import annotations

from datetime import datetime

from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability

from app.constants.enums.search_port_and_terminal import SearchPortAndTerminalState
from app.extensions.base_schema import BaseSchema
from app.services.searches.haulage_fcl_freight.schemas.search_haulage_fcl_freight_service_schema import \
    SearchHaulageFclFreightServiceRead
from app.services.searches.schemas.search_service_charge_schema import SearchServicesChargeRead


class SearchPortAndTerminalServiceBase(BaseSchema):
    """Base schema for SearchPortAndTerminalService shared fields."""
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
    operator_id: int | None = None
    service_provider_id: int | None = None
    container_size: str | None = None

    state: str | None = None


class SearchPortAndTerminalServiceCreate(SearchPortAndTerminalServiceBase):
    state: SearchPortAndTerminalState | None = SearchPortAndTerminalState.ACTIVE


class SearchPortAndTerminalServiceUpdate(BaseSchema):
    id: int
    """Schema used when updating a SearchPortAndTerminalService (all fields optional)."""
    location_id: int | None = None
    primary_service_id: int | None = None
    primary_service_type: str | None = None

    total_amount: float | None = None
    total_amount_currency: str | None = None

    is_primary_service: bool | None = None

    all_services_total_amount: float | None = None
    all_services_total_amount_currency: str | None = None

    state: str | None = None


class SearchPortAndTerminalServiceRead(SearchPortAndTerminalServiceBase):
    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

class SearchPortAndTerminalServiceWithCharges(SearchPortAndTerminalServiceRead):
    charges: list[SearchServicesChargeRead] = []