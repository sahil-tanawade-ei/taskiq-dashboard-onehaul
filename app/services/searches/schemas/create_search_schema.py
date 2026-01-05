from app.services.searches.schemas import SearchCreate, SearchRead
from app.services.searches.schemas.search_document import SearchDocumentCreate


class DocumentsCreateObject(SearchDocumentCreate):
    search_id: int | None = None

class CreateSearchRequest(SearchCreate):
    documents: list[DocumentsCreateObject] | None = None


class CreateSearchResponse(SearchRead):
    pass
