from app.constants.enums.search_documention_and_admin_charges import SearchDocumentationAndAdminChargesState
from app.services.searches.documentation_and_admin.schemas.search_documentation_and_admin_schema import (
    SearchDocumentationAndAdminChargesServiceCreate,
    SearchDocumentationAndAdminChargesServiceRead,
)


class CreateSearchDocumentationAndAdminChargesServiceRequest(SearchDocumentationAndAdminChargesServiceCreate):
    """Request DTO for creating a SearchDocumentationAndAdminChargesService."""
    state: SearchDocumentationAndAdminChargesState | None = SearchDocumentationAndAdminChargesState.ACTIVE


class CreateSearchDocumentationAndAdminChargesServiceResponse(SearchDocumentationAndAdminChargesServiceRead):
    id: int

