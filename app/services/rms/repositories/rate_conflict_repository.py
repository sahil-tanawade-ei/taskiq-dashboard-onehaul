from typing import cast

#from jedi.inference.value.iterable import Sequence
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.rms.models.rate_conflict import RateConflict
from app.services.rms.schemas.rate_conflict import RateConflictCreate, RateConflictRead


class RateConflictRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=RateConflict)

    async def create(self, create_dto: RateConflictCreate) -> RateConflictRead:
        try:
            rate_conflict = await self.find_or_initialized_by({
                "resource_type": create_dto.resource_type,
                "resource_id": create_dto.resource_id,
                "rate_detail_id": create_dto.rate_detail_id,
            })

            rate_conflict.conflict_type = create_dto.conflict_type
            rate_conflict.conflicted_resource_id = create_dto.conflicted_resource_id
            rate_conflict.resolved = create_dto.resolved

            rate_conflict = await self.add_and_flush(rate_conflict)

            return RateConflictRead.model_validate(rate_conflict)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e

    async def find_by_rate_detail_id(self, rate_detail_id: int) -> list[RateConflict]:
        query = select(RateConflict).where(RateConflict.rate_detail_id == rate_detail_id)
        result = await self.db_session.execute(query)
        return cast(list[RateConflict], result.scalars().all())

    async def mark_as_resolved(self, rate_conflict_id: int) -> RateConflictRead:
        rate_conflict = await self.find_by('id', rate_conflict_id)

        if not rate_conflict:
            raise AppDatabaseError(details={"rate_conflict_id": "Rate Conflict not found."})

        rate_conflict.resolved = True
        updated_rate_conflict = await self.update_and_flush(rate_conflict)

        return RateConflictRead.model_validate(updated_rate_conflict)
