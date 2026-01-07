from __future__ import annotations

from datetime import datetime
from typing import Any

from utility_app.constants.enums.global_enums import ServiceTerm

from app.constants.enums.searches_enums import SearchSeaFclFreightRequirementState
from app.extensions.base_schema import BaseSchema
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.schemas.tenant_location import TenantLocationReadSummary


class RequirementContainerObject(BaseSchema):
    id: int
    containers_count: int
    container_size: str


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
    containers_attributes: list[RequirementContainerObject]
    validity_start: datetime | None = None
    validity_end: datetime | None = None
    container_type: str
    cargo_weight: float = 0.0


class SearchSeaFclFreightRequirementCreate(SearchSeaFclFreightRequirementBase):
    state: SearchSeaFclFreightRequirementState = SearchSeaFclFreightRequirementState.ACTIVE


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
    state: SearchSeaFclFreightRequirementState
    created_at: datetime | None = None
    updated_at: datetime | None = None


class SearchSeaFclFreightRequirementReadSummary(BaseSchema):
    id: int
    search_id: int
    service_term: ServiceTerm
    container_type: str
    cargo_weight: float
    validity_start: datetime | None = None
    containers_attributes: list[RequirementContainerObject]


class ListSearchSeaFclFreightRequirementRead(BaseSchema):
    id: int
    search_id: int
    origin_location: TenantLocationReadSummary | None = None
    destination_location: TenantLocationReadSummary | None = None
