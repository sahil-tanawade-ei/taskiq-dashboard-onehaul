from datetime import datetime

from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class LocationReadSummary(BaseSchema):
    id: int
    name: str
    country_code: str | None = None


class OrganizationPocReadSummary(BaseSchema):
    id: int
    organization_persona_id: int
    organization_user_id: int | None = None
    name: str
    primary_email: str
    alternate_email: str | None = None
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    alternate_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None
    work_scope: str | None = None
    state: str
    created_at: datetime
    updated_at: datetime


class OrganizationAddressReadFull(BaseSchema):
    id: int
    organization_persona_id: int
    name: str
    address_type: str
    is_sez: bool
    tax_number: str
    address_line_1: str
    address_line_2: str | None = None
    city_id: int
    address_state_id: int
    country_id: int
    postal_code_id: int
    tags: list[str] | None = None
    state: str
    created_at: datetime
    updated_at: datetime
    city: LocationReadSummary | None = None
    address_state: LocationReadSummary | None = None
    country: LocationReadSummary | None = None
    postal_code: LocationReadSummary | None = None
    pocs: list[OrganizationPocReadSummary] | None = None


class ListOrganizationAddressesRequestDto(BaseListRequestDto):
    organization_persona_id: int


class ListOrganizationAddressesResponseDto(BaseListResponseDto):
    data: list[OrganizationAddressReadFull] = []

