from sqlalchemy.exc import SQLAlchemyError

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.models.search_document import SearchDocument
from app.services.searches.schemas.search_document import (
    SearchDocumentCreate,
    SearchDocumentRead,
)


class SearchDocumentRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=SearchDocument)

    async def create_search_document(
        self, dto: SearchDocumentCreate
    ) -> SearchDocumentRead:
        try:
            search_document = SearchDocument(**dto.to_dict())
            search_document = await self.add_and_flush(search_document)
            return SearchDocumentRead.model_validate(search_document)
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to create SearchDocument",
                details={"error": str(e)},
            ) from e
