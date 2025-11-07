from sqlalchemy import Select, or_
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.constants.enums.rms_enums import RateDetailState
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization import Organization
from app.services.rms.models.rate_detail import RateDetail
from app.services.rms.schemas.rate_detail import RateDetailCreate, RateDetailRead, RateDetailUpdate
from app.services.users.models.user import User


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
            for key, value in update_dto.to_dict(mode='python', exclude_unset=True).items():
                setattr(rate_detail, key, value)

            await self.db_session.flush()

            return RateDetailRead.model_validate(rate_detail)
        except Exception as e:
            raise e

    async def mark_as_active(self, rate_detail: RateDetail) -> RateDetailRead:
        try:
            rate_detail.state = RateDetailState.ACTIVE.value
            await self.update_and_flush(rate_detail)
            return RateDetailRead.model_validate(rate_detail)
        except Exception as e:
            raise e

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        if not search_query or not search_query.strip():
            return query

        search_term = f"%{search_query.strip()}%"

        query = query.join(RateDetail.organization).join(RateDetail.added_by_user)

        query = query.where(
            or_(
                Organization.legal_name.ilike(search_term),
                Organization.trade_name.ilike(search_term),
                User.name.ilike(search_term)
            )
        )

        return query
