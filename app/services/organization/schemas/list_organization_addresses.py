from datetime import datetime

from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.constants.enums.organization_enums import OrganizationAddressType, OrganizationAddressState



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


class SezProofReadSummary(BaseSchema):
    id: int
    document_name: str
    document_type: str
    document_category: str
    document_url: str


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
    state: str
    created_at: datetime
    updated_at: datetime
    city: LocationReadSummary | None = None
    address_state: LocationReadSummary | None = None
    country: LocationReadSummary | None = None
    postal_code: LocationReadSummary | None = None
    pocs: list[OrganizationPocReadSummary] | None = None
    sez_proof: SezProofReadSummary | None = None


class DirectFilterFields(BaseSchema):
    state: OrganizationAddressState | list[OrganizationAddressState] | None = None
    id: int | list[int] | None = None
    address_type: OrganizationAddressType | list[OrganizationAddressType] | None = None
    country_id: int | list[int] | None = None
    address_state_id: int | list[int] | None = None
    city_id: int | list[int] | None = None
    postal_code_id: int | list[int] | None = None
    is_sez: bool | list[bool] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListOrganizationAddressesRequestDto(BaseListRequestDto):
    organization_persona_id: int
    filters: AllowedFilterFields | None = None


class ListOrganizationAddressesResponseDto(BaseListResponseDto):
    data: list[OrganizationAddressReadFull] = []

