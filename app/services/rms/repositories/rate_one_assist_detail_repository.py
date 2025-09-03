from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.rms.models.rate_one_assist_detail import RateOneAssistDetail
from app.services.rms.schemas.rate_one_assist_detail import RateOneAssistDetailCreate, RateOneAssistDetailRead


class RateOneAssistDetailRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=RateOneAssistDetail)

    async def create_rate_one_assist_detail(self, create_dto: RateOneAssistDetailCreate) -> RateOneAssistDetailRead:
        rate_one_assist_detail = RateOneAssistDetail(**create_dto.to_dict(mode='python'))

        rate_one_assist_detail = await self.add_and_flush(rate_one_assist_detail)

        return RateOneAssistDetailRead.model_validate(rate_one_assist_detail)
