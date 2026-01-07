from app.constants.enums.organization_enums import (
    OrganizationAddressState,
    OrganizationDocumentCategory,
)
from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization_address import BaseOrganizationAddress


class UpdateOrganizationAddressSezProofDto(BaseSchema):
    document_name: str
    document_type: str
    document_category: OrganizationDocumentCategory
    document_url: str


class UpdateOrganizationAddressRequestDto(BaseOrganizationAddress):
    organization_address_id: int
    organization_persona_id: int
    sez_proof: UpdateOrganizationAddressSezProofDto | None = None


class UpdateOrganizationAddressResponseDto(BaseSchema):
    id: int
    state: OrganizationAddressState

