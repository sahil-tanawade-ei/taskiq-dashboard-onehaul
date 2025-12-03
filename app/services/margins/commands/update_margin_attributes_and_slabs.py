from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.models.margin_attribute import MarginAttribute
from app.services.margins.models.margin_attribute_value import MarginAttributeValue
from app.services.margins.models.margin_slab import MarginSlab
from app.services.margins.repositories.margin_attribute_repository import MarginAttributeRepository
from app.services.margins.repositories.margin_attribute_value_repository import MarginAttributeValueRepository
from app.services.margins.repositories.margin_slab_repository import MarginSlabRepository
from app.services.margins.schemas.margin_attribute import MarginAttributeRead
from app.services.margins.schemas.margin_attribute_value import MarginAttributeValueCreate, MarginAttributeValueRead
from app.services.margins.schemas.margin_slab import MarginSlabCreate, MarginSlabRead
from app.services.margins.schemas.update_margin_attributes_and_slabs import UpdateMarginAttributesAndSlabsRequest, UpdateMarginAttributesAndSlabsResponse


class UpdateMarginAttributesAndSlabs(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateMarginAttributesAndSlabsRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.margin_attribute_repo = MarginAttributeRepository(db_session)
        self.margin_attribute_value_repo = MarginAttributeValueRepository(db_session)
        self.margin_slab_repo = MarginSlabRepository(db_session)

    async def execute(self) -> MarginAttributeRead:
        # Find margin attribute by ID
        margin_attribute_model = await self.margin_attribute_repo.find_by_id(self.request_dto.margin_attribute_id)
        
        if not margin_attribute_model:
            raise AppDatabaseError(
                message="Margin attribute not found",
                details={"margin_attribute_id": self.request_dto.margin_attribute_id}
            )
        
        # Update state if provided
        if self.request_dto.state is not None:
            margin_attribute_model.state = self.request_dto.state
            await self.margin_attribute_repo.update_and_flush(margin_attribute_model)
        
        # Update margin attribute value if provided
        created_margin_attribute_value = None
        if self.request_dto.margin_attribute_value:
            # Delete existing margin attribute value if it exists
            delete_value_stmt = delete(MarginAttributeValue).where(
                MarginAttributeValue.margin_attribute_id == self.request_dto.margin_attribute_id
            )
            await self.db_session.execute(delete_value_stmt)
            await self.db_session.flush()
            
            # Extract slabs before creating value
            slabs_data = self.request_dto.margin_attribute_value.margin_slabs
            
            # Create new margin attribute value (exclude slabs from the dict)
            value_dict = self.request_dto.margin_attribute_value.to_dict(exclude={"margin_slabs"})
            value_dict["margin_attribute_id"] = self.request_dto.margin_attribute_id
            create_value_dto = MarginAttributeValueCreate.model_validate(value_dict)
            created_margin_attribute_value = await self.margin_attribute_value_repo.create_margin_attribute_value(create_value_dto)
            
            # Delete all existing slabs for this margin attribute
            delete_slabs_stmt = delete(MarginSlab).where(
                MarginSlab.margin_attribute_id == self.request_dto.margin_attribute_id
            )
            await self.db_session.execute(delete_slabs_stmt)
            await self.db_session.flush()
            
            # Create new slabs
            if slabs_data:
                for slab_data in slabs_data:
                    slab_dict = slab_data.to_dict()
                    slab_dict["margin_attribute_id"] = self.request_dto.margin_attribute_id
                    create_slab_dto = MarginSlabCreate.model_validate(slab_dict)
                    await self.margin_slab_repo.create_margin_slab(create_slab_dto)
        
        # Reload margin attribute to get updated data
        reloaded_margin_attribute = await self.margin_attribute_repo.find_by_id(self.request_dto.margin_attribute_id)
        
        # Construct response
        attribute_dict = {
            "id": reloaded_margin_attribute.id,
            "margin_id": reloaded_margin_attribute.margin_id,
            "state": reloaded_margin_attribute.state,
        }
        if created_margin_attribute_value:
            attribute_dict["margin_attribute_value"] = created_margin_attribute_value.to_dict()
        margin_attribute_read = MarginAttributeRead.model_validate(attribute_dict)
        
        return margin_attribute_read

