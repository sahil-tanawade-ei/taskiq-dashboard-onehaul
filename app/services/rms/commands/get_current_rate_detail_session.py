from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.schemas.get_current_rate_detail_session import GetCurrentRateDetailSessionRequest, \
    GetCurrentRateDetailSessionResponse
from app.services.rms.schemas.rate_detail_session import RateDetailSessionRead


class GetCurrentRateDetailSession(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: GetCurrentRateDetailSessionRequest):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.rate_detail_session_repo = RateDetailSessionRepository(db_session=db_session)

    async def execute(self) -> GetCurrentRateDetailSessionResponse:
        rate_detail_session = await self.rate_detail_session_repo.get_current_by_rate_detail_id(
            rate_detail_id=self.request_dto.rate_detail_id
        )

        return GetCurrentRateDetailSessionResponse.model_validate(rate_detail_session)
