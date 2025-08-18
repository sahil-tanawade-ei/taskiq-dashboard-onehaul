from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select

from app.constants.enums.rms_enums import RateDocumentState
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

    async def remove_existing_document(self, rate_detail_id: int) -> None:
        try:
            query = select(RateDocument).where(
                RateDocument.rate_detail_id == rate_detail_id,
                RateDocument.state == RateDocumentState.ACTIVE.value
            )

            documents = await self.execute_query(query)

            for document in documents:
                document.state = RateDocumentState.INACTIVE.value

            await self.db_session.flush()
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to remove existing rate document", details={"error": str(e)}) from e
