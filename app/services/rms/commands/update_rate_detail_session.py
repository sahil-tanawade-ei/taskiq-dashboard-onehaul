from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.schemas.update_rate_detail_session import (
    UpdateRateDetailSessionRequest,
    UpdateRateDetailSessionResponse,
)


class UpdateRateDetailSession(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: UpdateRateDetailSessionRequest):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_session_repo = RateDetailSessionRepository(db_session=db_session)

    async def execute(self) -> UpdateRateDetailSessionResponse:
        rate_detail_session = await self.rate_detail_session_repo.find_by_id(
            self.request_dto.id
        )

        updated_data = await self.rate_detail_session_repo.update_rate_detail_session(
            rate_detail_session=rate_detail_session,
            update_dto=self.request_dto,
        )

        return UpdateRateDetailSessionResponse.model_validate(updated_data)
