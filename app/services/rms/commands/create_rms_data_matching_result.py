from sqlalchemy.ext.asyncio import AsyncSession
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.models.rms_data_matching_result import RmsDataMatchingResult
from app.services.rms.schemas.rms_data_matching_result_schema import (
    RmsDataMatchingResultCreate,
    RmsDataMatchingResultRead,
)

from sqlalchemy import select


class CreateRmsDataMatchingResult(AsyncBaseCommand):
    def __init__(self, request_dto: RmsDataMatchingResultCreate, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto

    async def execute(self):
        stmt = select(RmsDataMatchingResult).where(
            RmsDataMatchingResult.query == self.request_dto.query,
            RmsDataMatchingResult.entity_type == self.request_dto.entity_type,
            RmsDataMatchingResult.entity_sub_type == self.request_dto.entity_sub_type
        )
        result = await self.db_session.execute(stmt)

        existing = result.scalar_one_or_none()

        if existing:
            for field, value in self.request_dto.to_dict().items():
                setattr(existing, field, value)
            await self.db_session.flush()

            return
        else:
            new_result = RmsDataMatchingResult(**self.request_dto.to_dict())
            self.db_session.add(new_result)
            await self.db_session.flush()

            return
