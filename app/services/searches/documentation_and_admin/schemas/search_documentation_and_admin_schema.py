from __future__ import annotations

from datetime import datetime

from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability

from app.extensions.base_schema import BaseSchema


class SearchDocumentationAndAdminChargesServiceBase(BaseSchema):
    """Base schema for SearchDocumentationAndAdminChargesService shared fields."""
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

    state: str | None = None


class SearchDocumentationAndAdminChargesServiceCreate(SearchDocumentationAndAdminChargesServiceBase):
    """Schema used when creating a documentation/admin charges service."""
    pass


class SearchDocumentationAndAdminChargesServiceUpdate(BaseSchema):
    """Schema used when updating a documentation/admin charges service — all fields optional."""
    location_id: int | None = None
    primary_service_id: int | None = None

    total_amount: float | None = None
    total_amount_currency: str | None = None

    is_primary_service: bool | None = None
    primary_service_type: str | None = None

    all_services_total_amount: float | None = None
    all_services_total_amount_currency: str | None = None

    state: str | None = None


class SearchDocumentationAndAdminChargesServiceRead(SearchDocumentationAndAdminChargesServiceBase):
    id: int

    created_at: datetime | None = None
    updated_at: datetime | None = None

