from app.constants.enums.search_documention_and_admin_charges import SearchDocumentationAndAdminChargesState
from app.services.searches.document_and_admin.schemas.search_document_and_admin_schema import (
    SearchDocumentAndAdminServiceCreate,
    SearchDocumentAndAdminServiceRead,
)


class CreateSearchDocumentAndAdminServiceRequest(SearchDocumentAndAdminServiceCreate):
    """Request DTO for creating a SearchDocumentAndAdminService."""
    state: SearchDocumentationAndAdminChargesState | None = SearchDocumentationAndAdminChargesState.ACTIVE


class CreateSearchDocumentAndAdminServiceResponse(SearchDocumentAndAdminServiceRead):
    id: int

