from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update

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
            slab_dict = margin_slab.to_dict()
            return MarginSlabRead.model_validate(slab_dict)
        except Exception as e:
            raise AppDatabaseError(message="Failed to update margin slab", details={"error": str(e)})

    async def mark_as_inactive(self, margin_slab: MarginSlab) -> MarginSlabRead:
        """ Mark a margin slab as inactive when it is deleted"""
        margin_slab.state = MarginSlabState.INACTIVE.value
        updated_margin_slab = await self.update_columns(margin_slab)

        return MarginSlabRead.model_validate(updated_margin_slab)
    
    async def mark_as_discontinued(self, margin_slab: MarginSlab) -> MarginSlabRead:
        """ Mark a margin slab as discontinued when it has been discontinued"""
        margin_slab.state = MarginSlabState.DISCONTINUED.value
        updated_margin_slab = await self.update_columns(margin_slab)

        return MarginSlabRead.model_validate(updated_margin_slab)

    async def bulk_update_slabs_inactive(self, margin_attribute_id: int) -> None:
        """Bulk update all slabs for a given margin_attribute_id to INACTIVE state having ACTIVE state only"""
        stmt = (
            update(MarginSlab)
            .where(MarginSlab.margin_attribute_id == margin_attribute_id, MarginSlab.state == MarginSlabState.ACTIVE.value)
            .values(state=MarginSlabState.INACTIVE.value)
        )
        await self.db_session.execute(stmt)
        await self.db_session.flush()
