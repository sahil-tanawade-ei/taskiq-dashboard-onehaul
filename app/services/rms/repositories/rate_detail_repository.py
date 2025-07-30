from sqlalchemy.ext.asyncio.session import AsyncSession

from app.extensions.base_repository import BaseRepository
from app.services.rms.models.rate_detail import RateDetail
from app.services.rms.schemas.rate_detail import RateDetailCreate, RateDetailRead


class RateDetailRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=RateDetail)

    async def create_rate_detail(self, rate_detail: RateDetailCreate) -> RateDetailRead:
        try:
            rate_detail = RateDetail(**rate_detail.to_dict())
            rate_detail = await self.add_and_flush(rate_detail)
            return RateDetailRead.model_validate(rate_detail)
        except Exception as e:
            raise e
