from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_one_assist_detail_repository import (
    RateOneAssistDetailRepository,
)
from app.services.rms.schemas.create_rate_one_assist_detail import (
    CreateRateOneAssistDetailRequest,
    CreateRateOneAssistDetailResponse,
)
from app.services.rms.schemas.rate_one_assist_detail import RateOneAssistDetailCreate


class CreateRateOneAssistDetail(AsyncBaseCommand):
    def __init__(self, request_dto: CreateRateOneAssistDetailRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.one_assist_repo = RateOneAssistDetailRepository(db_session=db_session)

    async def execute(self) -> CreateRateOneAssistDetailResponse:
        create_dto = RateOneAssistDetailCreate.model_validate(self.request_dto)

        rate_one_assist_detail = await self.one_assist_repo.create_rate_one_assist_detail(create_dto)

        return CreateRateOneAssistDetailResponse.model_validate(rate_one_assist_detail)
