from __future__ import annotations

from datetime import datetime

from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability

from app.constants.enums.search_documention_and_admin_charges import SearchDocumentationAndAdminChargesState
from app.extensions.base_schema import BaseSchema
from app.services.searches.schemas.search_service_charge_schema import SearchServicesChargeRead


class SearchDocumentAndAdminServiceBase(BaseSchema):
    """Base schema for SearchDocumentAndAdminService shared fields."""
    location_id: int | None = None
    primary_service_id: int | None = None

    total_amount: float | None = None
    total_amount_currency: str | None = None

    is_primary_service: bool | None = None
    primary_service_type: str | None = None
    applicability: ChargeCodeApplicability | None = None
    included_in_primary_service: bool | None = False
    all_services_total_amount: float | None = None
    all_services_total_amount_currency: str | None = None
    operator_id: int | None = None
    service_provider_id: int | None = None
    container_size: str | None = None
    containers_count: int | None = None
    container_type: str | None = None


class SearchDocumentAndAdminServiceCreate(SearchDocumentAndAdminServiceBase):
    """Schema used when creating a documentation/admin charges service."""
    state: SearchDocumentationAndAdminChargesState | None = SearchDocumentationAndAdminChargesState.ACTIVE.value


class SearchDocumentAndAdminServiceUpdate(SearchDocumentAndAdminServiceBase):
    """Schema used when updating a documentation/admin charges service — all fields optional."""
    id: int


class SearchDocumentAndAdminServiceRead(SearchDocumentAndAdminServiceBase):
    id: int
    state: SearchDocumentationAndAdminChargesState | None = None



class SearchDocumentAndAdminServiceWithCharges(SearchDocumentAndAdminServiceRead):
    charges: list[SearchServicesChargeRead] = []
