from typing import Any

from sqlalchemy.ext.asyncio.session import AsyncSession

from app.extensions.base_repository import BaseRepository
from app.services.rms.models.rate_detail import RateDetail
from app.services.rms.schemas.rate_detail import RateDetailCreate, RateDetailRead, RateDetailUpdate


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

    async def update_rate_detail(self, update_dto: RateDetailUpdate, rate_detail: RateDetail) -> RateDetailRead:
        try:
            for key, value in update_dto.to_dict(exclude_unset=True).items():
                setattr(rate_detail, key, value)

            await self.db_session.flush()

            return RateDetailRead.model_validate(rate_detail)
        except Exception as e:
            raise e
