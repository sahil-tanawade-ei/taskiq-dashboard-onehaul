from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.rms_enums import RateDetailSessionSessionType, RateDetailSessionState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.rms.models.rate_detail_session import RateDetailSession
from app.services.rms.schemas.rate_detail_session import (
    RateDetailSessionCreate,
    RateDetailSessionRead,
    RateDetailSessionUpdate,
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

    async def get_current_by_rate_detail_id(self, rate_detail_id: int) -> RateDetailSessionRead | None:
        try:
            query = (
                select(RateDetailSession).where(RateDetailSession.rate_detail_id == rate_detail_id).
                order_by(RateDetailSession.created_at.desc(), RateDetailSession.updated_at.desc()).limit(1)
            )

            rate_detail_sessions = await self.execute_query(query)

            if rate_detail_sessions:
                rate_detail_session = rate_detail_sessions[0]
            else:
                rate_detail_session = None

            return RateDetailSessionRead.model_validate(rate_detail_session) if rate_detail_session else None
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def get_session_with_type(
            self,
            rate_detail_id: int,
            session_type: RateDetailSessionSessionType,
            is_validated: bool = False
    ) -> RateDetailSessionRead | None:
        try:
            query = (
                select(RateDetailSession)
                .where(RateDetailSession.rate_detail_id == rate_detail_id)
                .where(RateDetailSession.session_type == session_type.value)
            )

            if is_validated:
                query = query.where(RateDetailSession.is_validated == True)

            query = query.order_by(RateDetailSession.created_at.desc()).limit(1)

            rate_detail_sessions = await self.execute_query(query)
            rate_detail_session = rate_detail_sessions[0] if rate_detail_sessions else None

            return (
                RateDetailSessionRead.model_validate(rate_detail_session)
                if rate_detail_session
                else None
            )

        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def update_rate_detail_session(
            self, rate_detail_session: RateDetailSession, update_dto: RateDetailSessionUpdate
    ) -> RateDetailSessionRead:
        try:

            for key, value in update_dto.to_dict(mode='python', exclude_unset=True).items():
                setattr(rate_detail_session, key, value)

            await self.update_and_flush(rate_detail_session)

            return RateDetailSessionRead.model_validate(rate_detail_session)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def update_rate_detail_session_state(
            self, rate_detail_session_id: int, new_state: RateDetailSessionState
    ) -> RateDetailSessionRead | None:
        try:
            rate_detail_session = await self.find_by_id(rate_detail_session_id)

            if not rate_detail_session:
                return None

            rate_detail_session.state = new_state.value
            await self.update_and_flush(rate_detail_session)

            return RateDetailSessionRead.model_validate(rate_detail_session)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def is_any_rate_validated(self, rate_detail_id: int) -> bool:
        try:
            query = (
                select(RateDetailSession)
                .where(RateDetailSession.rate_detail_id == rate_detail_id)
                .where(RateDetailSession.is_validated == True)
                .limit(1)
            )

            results = await self.execute_query(query)
            return len(results) > 0

        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
