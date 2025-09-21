from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_conflict_repository import RateConflictRepository
from app.services.rms.schemas.create_rate_conflict import (
    CreateRateConflictRequest,
    CreateRateConflictResponse,
)
from app.services.rms.schemas.rate_conflict import RateConflictCreate


class CreateRateConflict(AsyncBaseCommand):
    def __init__(self, request_dto: CreateRateConflictRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_conflict_repo = RateConflictRepository(db_session=self.db_session)

    async def execute(self) -> CreateRateConflictResponse:
        create_dto = RateConflictCreate.model_validate(self.request_dto)

        rate_conflict = await self.rate_conflict_repo.create(create_dto=create_dto)

        return CreateRateConflictResponse.model_validate(rate_conflict)
