from app.services.searches.documentation_and_admin.schemas.search_documentation_and_admin_schema import (
    SearchDocumentationAndAdminChargesServiceCreate,
    SearchDocumentationAndAdminChargesServiceRead,
)


class CreateSearchDocumentationAndAdminChargesServiceRequest(SearchDocumentationAndAdminChargesServiceCreate):
    """Request DTO for creating a SearchDocumentationAndAdminChargesService."""
    pass


class CreateSearchDocumentationAndAdminChargesServiceResponse(SearchDocumentationAndAdminChargesServiceRead):
    id: int

