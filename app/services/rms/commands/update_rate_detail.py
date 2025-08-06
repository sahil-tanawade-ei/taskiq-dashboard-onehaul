from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.update_rate_detail import (
    UpdateRateDetailRequest,
    UpdateRateDetailResponse,
)


class UpdateRateDetail(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateRateDetailRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)

    async def execute(self) -> UpdateRateDetailResponse:
        rate_detail = await self.rate_detail_repo.find_by_id(self.request_dto.id)

        if not rate_detail:
            raise AppValidationError(details={"id": "Rate detail not found"})

        rate_detail = await self.rate_detail_repo.update_rate_detail(self.request_dto, rate_detail)

        return UpdateRateDetailResponse.model_validate(rate_detail)
