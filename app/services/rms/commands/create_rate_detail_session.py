from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.models.rate_detail_session import RateDetailSession
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionRequest, \
    CreateRateDetailSessionResponse


class CreateRateDetailSession(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CreateRateDetailSessionRequest):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.rate_session_repo = RateDetailSessionRepository(db_session)

    async def execute(self) -> CreateRateDetailSessionResponse:
        create_dto = CreateRateDetailSessionRequest.model_validate(self.request_dto)


        created_rate_detail_session = await self.rate_session_repo.create(create_dto)
        return CreateRateDetailSessionResponse(**created_rate_detail_session.model_dump())
