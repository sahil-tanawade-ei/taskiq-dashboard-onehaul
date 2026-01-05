from app.constants.enums.organization_enums import OrganizationDocumentVerificationState, OrganizationDocumentState, OrganizationDocumentCategory
from app.constants.enums.organization_enums import OrganizationDocumentState
from app.extensions.base_schema import BaseSchema


class BaseOrganizationDocument(BaseSchema):
    organization_persona_id: int
    document_name: str
    document_type: str
    document_category: OrganizationDocumentCategory
    document_url: str
    source_id: int
    source_type: str


class CreateOrganizationDocumentRequestDto(BaseOrganizationDocument):
    pass


class OrganizationDocumentCreate(BaseOrganizationDocument):
    verification_state: str = OrganizationDocumentVerificationState.VERIFIED.value
    state: str = OrganizationDocumentState.ACTIVE.value


class OrganizationDocumentRead(BaseOrganizationDocument):
    id: int
    verification_state: str
    state: str


class CreateOrganizationDocumentResponseDto(BaseSchema):
    id: int
    organization_persona_id: int
    document_category: OrganizationDocumentCategory
    document_name: str
    document_type: str
    document_url: str
    verification_state: str
    state: str

