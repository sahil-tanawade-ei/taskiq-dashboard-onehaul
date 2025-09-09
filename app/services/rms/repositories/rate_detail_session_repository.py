from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.rms.models.rate_detail_session import RateDetailSession
from app.services.rms.schemas.rate_detail_session import (
    RateDetailSessionCreate,
    RateDetailSessionRead,
)


class RateDetailSessionRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=RateDetailSession)

    async def create(self, rate_detail_session: RateDetailSessionCreate) -> RateDetailSessionRead:
        try:
            rate_detail_session = RateDetailSession(**rate_detail_session.to_dict())
            await self.add_and_flush(rate_detail_session)
            return RateDetailSessionRead.model_validate(rate_detail_session)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
