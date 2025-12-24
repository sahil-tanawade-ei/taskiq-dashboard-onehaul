from datetime import datetime

from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class OrganizationDocumentReadSummary(BaseSchema):
    id: int
    organization_persona_id: int
    document_name: str
    document_type: str
    document_url: str
    verification_state: str
    state: str
    created_at: datetime
    updated_at: datetime


class ListOrganizationDocumentsRequestDto(BaseListRequestDto):
    organization_persona_id: int


class ListOrganizationDocumentsResponseDto(BaseListResponseDto):
    data: list[OrganizationDocumentReadSummary] = []

