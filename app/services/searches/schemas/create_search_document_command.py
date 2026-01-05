from app.services.searches.schemas.search_document import (
    SearchDocumentCreate,
    SearchDocumentRead,
)


class CreateSearchDocumentCommandRequest(SearchDocumentCreate):
    pass


class CreateSearchDocumentCommandResponse(SearchDocumentRead):
    pass
