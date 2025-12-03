from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.margins.models.margin_attribute import MarginAttribute
from app.services.margins.schemas.margin_attribute import (
    MarginAttributeCreate,
    MarginAttributeRead,
    MarginAttributeUpdate,
    MarginAttributeState
)


class MarginAttributeRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=MarginAttribute)

    async def create_margin_attribute(self, dto: MarginAttributeCreate) -> MarginAttributeRead:
        margin_attribute = MarginAttribute(**dto.to_dict())
        try:
            await self.add_and_flush(margin_attribute)
            # Use to_dict() to avoid accessing relationships during validation
            attribute_dict = margin_attribute.to_dict()
            return MarginAttributeRead.model_validate(attribute_dict)
        except Exception as e:
            raise AppDatabaseError(message="Failed to create margin attribute", details={"error": str(e)})

    async def update_margin_attribute(self, dto: MarginAttributeUpdate) -> MarginAttributeRead:
        margin_attribute = await self.find_by_id(dto.id)

        if not margin_attribute:
            raise AppDatabaseError(message="Margin attribute not found", details={"id": dto.id})

        update_fields = dto.to_dict(exclude_unset=True, exclude={"id"})

        for field, value in update_fields.items():
            setattr(margin_attribute, field, value)

        try:
            await self.update_and_flush(margin_attribute)
            # Use to_dict() to avoid accessing relationships during validation
            attribute_dict = margin_attribute.to_dict()
            return MarginAttributeRead.model_validate(attribute_dict)
        except Exception as e:
            raise AppDatabaseError(message="Failed to update margin attribute", details={"error": str(e)})

    async def mark_as_inactive(self, margin_attribute_id: int) -> MarginAttributeRead:
        margin_attribute = await self.find_by_id(margin_attribute_id)

        if not margin_attribute:
            raise AppDatabaseError(message="Margin attribute not found", details={"id": margin_attribute_id})

        await self.update_columns(margin_attribute, state=MarginAttributeState.INACTIVE.value)
        # Use to_dict() to avoid accessing relationships during validation
        attribute_dict = margin_attribute.to_dict()
        return MarginAttributeRead.model_validate(attribute_dict)