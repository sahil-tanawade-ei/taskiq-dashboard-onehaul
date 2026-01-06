from __future__ import annotations

from datetime import datetime
from typing import Any

from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.constants.enums.search_sea_fcl_freight import SearchSeaFclFreightServiceState
from app.extensions.base_schema import BaseSchema
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateFreeDays,
)
from app.services.searches.schemas.search_service_charge_schema import SearchServicesChargeRead


class SearchSeaFclFreightServiceBase(BaseSchema):
    """Base schema with shared fields for a SearchSeaFclFreightService."""
    rate_card_id: int

    origin_location_id: int | None = None
    destination_location_id: int | None = None

    movement_type: SeaFclFreightRateMovementType | None = None
    movement_via_location_ids: list[int] | None = None
    state: SearchSeaFclFreightServiceState | None = None
    operator_id: int | None = None
    service_provider_id: int | None = None
    total_amount: float | None = None
    total_amount_currency: str | None = None
    is_primary_service: bool | None = None
    rate_source_id: int | None = None
    rate_source_type: str | None = None
    all_services_total_amount: float | None = None
    all_services_total_amount_currency: str | None = None
    container_size: str
    containers_count: int | None = None
    container_type: str | None = None
    base_margin_attributes: dict[str, Any] | None = None
    general_margin_attributes: dict[str, Any] | None = None
    container_id: int
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None
    included_services: list[ServiceType] | None = []


class SearchSeaFclFreightServiceCreate(SearchSeaFclFreightServiceBase):
    state: SearchSeaFclFreightServiceState | None = SearchSeaFclFreightServiceState.ACTIVE


class SearchSeaFclFreightServiceUpdate(BaseSchema):
    id: int


    operator_id: int | None = None
    service_provider_id: int | None = None

    total_amount: float | None = None
    total_amount_currency: str | None = None

    is_primary_service: bool | None = None

    all_services_total_amount: float | None = None
    all_services_total_amount_currency: str | None = None

    origin_free_days: dict[str, Any] | None = None
    destination_free_days: dict[str, Any] | None = None


class SearchSeaFclFreightServiceRead(SearchSeaFclFreightServiceBase):
    id: int
    rate_card_id: int

    created_at: datetime | None = None
    updated_at: datetime | None = None


class SearchSeaFclFreightServiceSummary(SearchSeaFclFreightServiceBase):
    pass


class SearchSeaFclFreightServiceWithCharges(SearchSeaFclFreightServiceRead):
    charges: list[SearchServicesChargeRead] = []

