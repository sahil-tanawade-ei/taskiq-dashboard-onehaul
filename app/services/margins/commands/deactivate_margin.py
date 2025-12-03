from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.margin_enums import MarginState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.models.margin import Margin
from app.services.margins.models.margin_attribute import MarginAttribute
from app.services.margins.models.margin_attribute_value import MarginAttributeValue
from app.services.margins.models.margin_slab import MarginSlab
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.repositories.margin_attribute_repository import MarginAttributeRepository
from app.services.margins.repositories.margin_attribute_value_repository import MarginAttributeValueRepository
from app.services.margins.repositories.margin_slab_repository import MarginSlabRepository
from app.services.margins.schemas.margin import MarginRead
from app.services.margins.schemas.deactivate_margin import DeactivateMarginRequest


class DeactivateMargin(AsyncBaseCommand):
    def __init__(self, request_dto: DeactivateMarginRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.margin_repo = MarginRepository(db_session)
        self.margin_attribute_repo = MarginAttributeRepository(db_session)
        self.margin_attribute_value_repo = MarginAttributeValueRepository(db_session)
        self.margin_slab_repo = MarginSlabRepository(db_session)

    async def execute(self) -> MarginRead:
        # Find margin by ID
        margin = await self.margin_repo.find_by_id(self.request_dto.margin_id)
        
        if not margin:
            raise AppDatabaseError(
                message="Margin not found",
                details={"margin_id": self.request_dto.margin_id}
            )
        
        # Update margin state to inactive
        await self.margin_repo.mark_as_inactive(margin.id)
        
        # Find all margin attributes for this margin
        query = select(MarginAttribute).where(MarginAttribute.margin_id == self.request_dto.margin_id)
        result = await self.db_session.execute(query)
        margin_attributes = result.scalars().all()
        
        # Update all margin attributes state to inactive
        for margin_attribute in margin_attributes:
            await self.margin_attribute_repo.mark_as_inactive(margin_attribute.id)
            
            # Find and update margin attribute value state to inactive if it exists
            value_query = select(MarginAttributeValue).where(
                MarginAttributeValue.margin_attribute_id == margin_attribute.id
            )
            value_result = await self.db_session.execute(value_query)
            margin_attribute_value = value_result.scalar_one_or_none()
            
            if margin_attribute_value:
                await self.margin_attribute_value_repo.mark_as_inactive(margin_attribute_value.id)
            
            # Find and update all margin slabs state to inactive
            slabs_query = select(MarginSlab).where(
                MarginSlab.margin_attribute_id == margin_attribute.id
            )
            slabs_result = await self.db_session.execute(slabs_query)
            margin_slabs = slabs_result.scalars().all()
            
            for margin_slab in margin_slabs:
                await self.margin_slab_repo.mark_as_inactive(margin_slab.id)
        
        # Reload margin to get updated data
        updated_margin = await self.margin_repo.find_by_id(self.request_dto.margin_id)
        
        if not updated_margin:
            raise AppDatabaseError(
                message="Margin not found after update",
                details={"margin_id": self.request_dto.margin_id}
            )
        
        # Use to_dict() to avoid accessing relationships during validation
        margin_dict = updated_margin.to_dict()
        return MarginRead.model_validate(margin_dict)

