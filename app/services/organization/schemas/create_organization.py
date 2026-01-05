from pydantic import EmailStr

from app.constants.enums.organization_enums import (
    OrganizationAddressType,
    OrganizationDocumentCategory,
    OrganizationPersonaType,
    WorkScope,
)
from app.extensions.base_schema import BaseSchema


class CreateOrganizationContactDto(BaseSchema):
    name: str
    email: EmailStr
    alternate_email: EmailStr | None = None
    primary_mobile_country_code: str | None = None
    primary_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None
    alternate_mobile_number: str | None = None
    work_scope: WorkScope | None = None
    tags: list[str] | None = None


class CreateDocumentRequestDto(BaseSchema):
    document_name: str
    document_type: str
    document_category: OrganizationDocumentCategory
    document_url: str


class CreateOrganizationAddressDto(BaseSchema):
    name: str
    address_types: list[OrganizationAddressType]
    is_sez: bool = False
    tax_number: str
    address_line_1: str
    address_line_2: str | None = None
    city_id: int
    address_state_id: int
    country_id: int
    postal_code_id: int
    tags: list[str] | None = None
    sez_proof: CreateDocumentRequestDto | None = None


class CreateOrganizationStakeholderDto(BaseSchema):
    mapped_to: str
    stakeholder_id: int
    stakeholder_type: str
    stakeholder_rm_ids: list[int] | None = None
    functional_mapping_id: int | None = None
    service_type: str | None = None


class CreateOrganizationRequestDto(BaseSchema):
    country_id: int
    tax_number: str
    legal_name: str
    trade_name: str
    persona_type: OrganizationPersonaType
    business_name: str | None = None
    business_type: str | None = None
    added_by_user_id: int | None = None
    legal_proof: CreateDocumentRequestDto
    contact: CreateOrganizationContactDto
    address: CreateOrganizationAddressDto
    stakeholder: CreateOrganizationStakeholderDto


class CreateOrganizationResponseDto(BaseSchema):
    organization_persona_id: int
    message: str
