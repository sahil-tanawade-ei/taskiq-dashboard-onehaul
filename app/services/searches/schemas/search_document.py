from app.constants.enums.searches_enums import SearchDocumentType, SearchDocumentState
from app.extensions.base_schema import BaseSchema


class BaseSearchDocument(BaseSchema):
    search_id: int
    document_type: SearchDocumentType
    url: str


class SearchDocumentCreate(BaseSearchDocument):
    state: SearchDocumentState = SearchDocumentState.ACTIVE


class SearchDocumentRead(BaseSearchDocument):
    id: int
