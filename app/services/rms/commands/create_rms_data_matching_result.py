from sqlalchemy.ext.asyncio import AsyncSession
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.models.rms_data_matching_result import RmsDataMatchingResult
from app.services.rms.schemas.rms_data_matching_result_schema import (
    RmsDataMatchingResultCreate,
    RmsDataMatchingResultRead,
)


class CreateRmsDataMatchingResult(AsyncBaseCommand):
    def __init__(self, request_dto: RmsDataMatchingResultCreate, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto

    async def execute(self) -> None:
        new_result = RmsDataMatchingResult.model_validate(self.request_dto)

        self.db_session.add(new_result)

        await self.db_session.flush()

        return None
