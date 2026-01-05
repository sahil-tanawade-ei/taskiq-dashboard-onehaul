from datetime import datetime

from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.constants.enums.organization_enums import OrganizationDocumentType, OrganizationDocumentVerificationState, OrganizationDocumentCategory
from app.services.organization.schemas.list_organization_personas import AdditionOverlapFilter
from app.constants.enums.organization_enums import OrganizationDocumentState


class OrganizationDocumentReadSummary(BaseSchema):
    id: int
    organization_persona_id: int
    document_name: str
    document_type: str
    document_url: str
    verification_state: str
    document_category: str | None = None
    state: str
    created_at: datetime
    updated_at: datetime


class AdditionOverlapFilter(BaseSchema):
    addition_start_date: str
    addition_end_date: str


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    state: OrganizationDocumentState | list[OrganizationDocumentState] | None = None
    document_type: OrganizationDocumentType | list[OrganizationDocumentType] | None = None
    verification_state: OrganizationDocumentVerificationState | list[OrganizationDocumentVerificationState] | None = None
    document_category: OrganizationDocumentCategory | list[OrganizationDocumentCategory] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    added_by_user_id: int | list[int] | None = None
    addition_overlap: AdditionOverlapFilter | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListOrganizationDocumentsRequestDto(BaseListRequestDto):
    organization_persona_id: int
    filters: AllowedFilterFields | None = None

class ListOrganizationDocumentsResponseDto(BaseListResponseDto):
    data: list[OrganizationDocumentReadSummary] = []

