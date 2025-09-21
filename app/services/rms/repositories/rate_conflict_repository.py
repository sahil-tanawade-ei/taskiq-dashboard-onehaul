from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.rms.models.rate_conflict import RateConflict
from app.services.rms.schemas.rate_conflict import RateConflictCreate, RateConflictRead


class RateConflictRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=RateConflict)

    async def create(self, create_dto: RateConflictCreate) -> RateConflictRead:
        try:
            new_rate_conflict = RateConflict(**create_dto.to_dict())
            new_rate_conflict = await self.add_and_flush(new_rate_conflict)
            return RateConflictRead.model_validate(new_rate_conflict)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
