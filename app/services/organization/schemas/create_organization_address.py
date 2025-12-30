from app.constants.enums.organization_enums import OrganizationDocumentCategory
from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.create_organization_poc import CreateOrganizationPocRequestDto   
from app.services.organization.schemas.organization_address import BaseOrganizationAddress
from app.services.organization.schemas.create_organization_document import CreateOrganizationDocumentRequestDto


class CreateOrganizationAddressSezProofDto(BaseSchema):
    document_name: str
    document_type: str
    document_category: OrganizationDocumentCategory
    document_url: str


class CreateOrganizationAddressRequestDto(BaseOrganizationAddress):
    organization_persona_id: int
    organization_poc: CreateOrganizationPocRequestDto
    sez_proof: CreateOrganizationAddressSezProofDto | None = None


class OrganizationAddressCreate(BaseOrganizationAddress):
    organization_persona_id: int


class CreateOrganizationAddressResponseDto(BaseSchema):
    organization_address_id: int
    organization_poc_id: int
    organization_address_poc_id: int
