from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.margins.models.margin import Margin
from app.services.margins.schemas.margin import MarginCreate, MarginRead, MarginUpdate, MarginState


class MarginRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=Margin)

    async def create_margin(self, dto: MarginCreate) -> MarginRead:
        margin = Margin(**dto.to_dict())
        try:
            await self.add_and_flush(margin)
            # Use to_dict() to avoid accessing relationships during validation
            margin_dict = margin.to_dict()
            return MarginRead.model_validate(margin_dict)
        except Exception as e:
            raise AppDatabaseError(message="Failed to create margin", details={"error": str(e)})

    async def update_margin(self, dto: MarginUpdate) -> MarginRead:
        margin = await self.find_by_id(dto.id)

        if not margin:
            raise AppDatabaseError(message="Margin not found", details={"id": dto.id})

        update_fields = dto.to_dict(exclude_unset=True, exclude={"id"})

        for field, value in update_fields.items():
            setattr(margin, field, value)

        try:
            await self.update_and_flush(margin)
            # Use to_dict() to avoid accessing relationships during validation
            margin_dict = margin.to_dict()
            return MarginRead.model_validate(margin_dict)
        except Exception as e:
            raise AppDatabaseError(message="Failed to update margin", details={"error": str(e)})

    async def mark_as_inactive(self, margin_id: int) -> MarginRead:
        margin = await self.find_by_id(margin_id)

        if not margin:
            raise AppDatabaseError(message="Margin not found", details={"id": margin_id})

        await self.update_columns(margin, state=MarginState.INACTIVE.value)
        # Use to_dict() to avoid accessing relationships during validation
        margin_dict = margin.to_dict()
        return MarginRead.model_validate(margin_dict)
