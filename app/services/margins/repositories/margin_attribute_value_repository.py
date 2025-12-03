from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.margin_enums import MarginAttributeValueState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.margins.models.margin_attribute_value import MarginAttributeValue
from app.services.margins.schemas.margin_attribute_value import (
    BaseMarginAttributeValue,
    MarginAttributeValueRead,
    MarginAttributeValueUpdate,
)

class MarginAttributeValueRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=MarginAttributeValue)

    async def create_margin_attribute_value(self, dto: BaseMarginAttributeValue) -> MarginAttributeValueRead:
        value_dict = dto.to_dict()
        margin_attribute_value = MarginAttributeValue(**value_dict)
        try:
            await self.add_and_flush(margin_attribute_value)
            # Use to_dict() to avoid accessing relationships during validation
            value_dict = margin_attribute_value.to_dict()
            return MarginAttributeValueRead.model_validate(value_dict)
        except Exception as e:
            raise AppDatabaseError(message="Failed to create margin attribute value", details={"error": str(e)})   


    async def update_margin_attribute_value(self, dto: MarginAttributeValueUpdate) -> MarginAttributeValueRead:
        margin_attribute_value = await self.find_by_id(dto.id)

        if not margin_attribute_value:
            raise AppDatabaseError(message="Margin attribute value not found", details={"id": dto.id})

        update_fields = dto.to_dict(exclude_unset=True, exclude={"id"})

        for field, value in update_fields.items():
            setattr(margin_attribute_value, field, value)
        await self.update_and_flush(margin_attribute_value)
        # Use to_dict() to avoid accessing relationships during validation
        value_dict = margin_attribute_value.to_dict()
        return MarginAttributeValueRead.model_validate(value_dict)

    async def mark_as_inactive(self, margin_attribute_value_id: int) -> MarginAttributeValueRead:
        margin_attribute_value = await self.find_by_id(margin_attribute_value_id)

        if not margin_attribute_value:
            raise AppDatabaseError(message="Margin attribute value not found", details={"id": margin_attribute_value_id})

        await self.update_columns(margin_attribute_value, state=MarginAttributeValueState.INACTIVE.value)
        # Use to_dict() to avoid accessing relationships during validation
        value_dict = margin_attribute_value.to_dict()
        return MarginAttributeValueRead.model_validate(value_dict)

