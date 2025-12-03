from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.margin_enums import MarginSlabState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.margins.models.margin_slab import MarginSlab
from app.services.margins.schemas.margin_slab import BaseMarginSlab, MarginSlabRead, MarginSlabUpdate

class MarginSlabRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=MarginSlab)

    async def create_margin_slab(self, dto: BaseMarginSlab) -> MarginSlabRead:
        margin_slab = MarginSlab(**dto.to_dict())
        try:
            await self.add_and_flush(margin_slab)
            # Use to_dict() to avoid accessing relationships during validation
            slab_dict = margin_slab.to_dict()
            return MarginSlabRead.model_validate(slab_dict)
        except Exception as e:
            raise AppDatabaseError(message="Failed to create margin slab", details={"error": str(e)})

    async def update_margin_slab(self, dto: MarginSlabUpdate) -> MarginSlabRead:
        margin_slab = await self.find_by_id(dto.id)

        if not margin_slab:
            raise AppDatabaseError(message="Margin slab not found", details={"id": dto.id})

        update_fields = dto.to_dict(exclude_unset=True, exclude={"id"})

        for field, value in update_fields.items():
            setattr(margin_slab, field, value)

        try:
            await self.update_and_flush(margin_slab)
            # Use to_dict() to avoid accessing relationships during validation
            slab_dict = margin_slab.to_dict()
            return MarginSlabRead.model_validate(slab_dict)
        except Exception as e:
            raise AppDatabaseError(message="Failed to update margin slab", details={"error": str(e)})

    async def mark_as_inactive(self, margin_slab_id: int) -> MarginSlabRead:
        margin_slab = await self.find_by_id(margin_slab_id)

        if not margin_slab:
            raise AppDatabaseError(message="Margin slab not found", details={"id": margin_slab_id})

        await self.update_columns(margin_slab, state=MarginSlabState.INACTIVE.value)
        # Use to_dict() to avoid accessing relationships during validation
        slab_dict = margin_slab.to_dict()
        return MarginSlabRead.model_validate(slab_dict)
