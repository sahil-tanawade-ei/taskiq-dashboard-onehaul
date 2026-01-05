from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.margins.models.margin_attribute import MarginAttribute
from app.services.margins.schemas.margin_attribute import (
    MarginAttributeCreate,
    MarginAttributeRead,
    MarginAttributeState,
)


class MarginAttributeRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=MarginAttribute)

    async def create_margin_attribute(self, dto: MarginAttributeCreate) -> MarginAttributeRead:
        margin_attribute = MarginAttribute(**dto.to_dict())
        try:
            await self.add_and_flush(margin_attribute)
            attribute_dict = margin_attribute.to_dict()
            return MarginAttributeRead.model_validate(attribute_dict)
        except Exception as e:
            raise AppDatabaseError(message="Failed to create margin attribute", details={"error": str(e)})


    async def mark_as_discontinued(self, margin_attribute: MarginAttribute) -> MarginAttributeRead:
        """ Mark a margin attribute as discontinued when it has been discontinued"""
        margin_attribute.state = MarginAttributeState.DISCONTINUED.value
        updated_margin_attribute = await self.update_columns(margin_attribute)

        return MarginAttributeRead.model_validate(updated_margin_attribute)