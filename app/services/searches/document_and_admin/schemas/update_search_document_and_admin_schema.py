from app.services.searches.document_and_admin.schemas.search_document_and_admin_schema import (
    SearchDocumentAndAdminServiceUpdate,
    SearchDocumentAndAdminServiceRead,
)


class UpdateSearchDocumentAndAdminServiceRequest(SearchDocumentAndAdminServiceUpdate):
    pass


class UpdateSearchDocumentAndAdminServiceResponse(SearchDocumentAndAdminServiceRead):
    pass

