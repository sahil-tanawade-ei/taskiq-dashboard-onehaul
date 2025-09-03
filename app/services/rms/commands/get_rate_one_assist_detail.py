from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.models.rate_one_assist_detail import RateOneAssistDetail
from app.services.rms.repositories.rate_one_assist_detail_repository import (
    RateOneAssistDetailRepository,
)
from app.services.rms.schemas.get_rate_one_assist_detail import (
    GetRateOneAssistDetailRequest,
    GetRateOneAssistDetailResponse,
)


class GetRateOneAssistDetail(AsyncBaseCommand):
    def __init__(self, request_dto: GetRateOneAssistDetailRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.one_assist_repo = RateOneAssistDetailRepository(db_session=self.db_session)

    async def execute(self) -> GetRateOneAssistDetailResponse:
        query = select(RateOneAssistDetail).where(
            RateOneAssistDetail.rate_detail_id == self.request_dto.rate_detail_id
        ).options(
            selectinload(RateOneAssistDetail.origin_country),
            selectinload(RateOneAssistDetail.destination_country),
            selectinload(RateOneAssistDetail.operator),
            selectinload(RateOneAssistDetail.commodity),
            selectinload(RateOneAssistDetail.container),
        )

        result = await self.one_assist_repo.execute_query(query)

        rate_one_assist_detail = result[0] if result else None

        response = GetRateOneAssistDetailResponse.model_validate(
            {"rate_detail_id": self.request_dto.rate_detail_id}
        )

        if rate_one_assist_detail:
            response = GetRateOneAssistDetailResponse.model_validate(rate_one_assist_detail)

        return response
