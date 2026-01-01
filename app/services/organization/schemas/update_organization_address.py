from app.constants.enums.organization_enums import OrganizationDocumentCategory
from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization_address import BaseOrganizationAddress
from app.constants.enums.organization_enums import OrganizationAddressState


class UpdateOrganizationAddressSezProofDto(BaseSchema):
    document_name: str
    document_type: str
    document_category: OrganizationDocumentCategory
    document_url: str


class UpdateOrganizationAddressRequestDto(BaseOrganizationAddress):
    id: int
    sez_proof: UpdateOrganizationAddressSezProofDto | None = None


class UpdateOrganizationAddressResponseDto(BaseSchema):
    id: int
    state: OrganizationAddressState

