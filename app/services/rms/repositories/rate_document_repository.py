from sqlalchemy.exc import SQLAlchemyError

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.rms.models.rate_document import RateDocument
from app.services.rms.schemas.rate_document import RateDocumentCreate, RateDocumentRead


class RateDocumentRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=RateDocument)

    async def create_rate_document(self, dto: RateDocumentCreate) -> RateDocumentRead:
        try:
            rate_document = RateDocument(**dto.to_dict())
            rate_document = await self.add_and_flush(rate_document)
            return RateDocumentRead.model_validate(rate_document)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create rate document", details={"error": str(e)}) from e
