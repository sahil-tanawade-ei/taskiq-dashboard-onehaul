from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.models.margin import Margin
from app.services.margins.models.margin_attribute import MarginAttribute
from app.services.margins.models.margin_slab import MarginSlab
from app.services.margins.schemas.get_margin import GetMarginRequest, GetMarginResponse, MarginAttributeWithDetails
from app.services.margins.schemas.margin import MarginRead
from app.services.margins.schemas.margin_attribute_value import MarginAttributeValueRead
from app.services.margins.schemas.margin_slab import MarginSlabRead


class GetMargin(AsyncBaseCommand):
    def __init__(self, request_dto: GetMarginRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto

    async def execute(self) -> GetMarginResponse:
        # Fetch margin with relationships
        margin_query = (
            select(Margin)
            .where(Margin.id == self.request_dto.id)
            .options(
                selectinload(Margin.margin_attributes).selectinload(MarginAttribute.margin_attribute_value),
                selectinload(Margin.margin_attributes).selectinload(MarginAttribute.margin_slabs)
            )
        )
        
        result = await self.db_session.execute(margin_query)
        margin = result.scalars().first()

        if not margin:
            raise AppDatabaseError(message="Margin not found", details={"id": self.request_dto.id})
        
        # Build margin read
        margin_read = MarginRead.model_validate(margin)

        # Build margin attributes with details
        margin_attributes_with_details = []
        
        for attribute in margin.margin_attributes:
            # Get attribute value (single value, one-to-one)
            attribute_value = None
            if attribute.margin_attribute_value:
                attribute_value = MarginAttributeValueRead.model_validate(attribute.margin_attribute_value)
            
            # Build slabs
            slabs = [MarginSlabRead.model_validate(slab) for slab in attribute.margin_slabs]
            
            # Build attribute with details
            attribute_dict = {
                "id": attribute.id,
                "state": attribute.state,
                "margin_slabs": slabs
            }
            if attribute_value:
                attribute_dict["margin_attribute_value"] = attribute_value.to_dict()

            margin_attribute_with_details = MarginAttributeWithDetails.model_validate(attribute_dict)
            margin_attributes_with_details.append(margin_attribute_with_details)

        # Flatten margin fields into response
        margin_dict = margin_read.to_dict()
        margin_dict["margin_attributes"] = margin_attributes_with_details
        
        return GetMarginResponse.model_validate(margin_dict)

