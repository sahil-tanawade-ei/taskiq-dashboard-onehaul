from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.margin_enums import MarginState
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.repositories.margin_attribute_repository import MarginAttributeRepository
from app.services.margins.repositories.margin_attribute_value_repository import MarginAttributeValueRepository
from app.services.margins.repositories.margin_slab_repository import MarginSlabRepository
from app.services.margins.schemas.margin_attribute import MarginAttributeRead, MarginAttributeCreate
from app.services.margins.schemas.margin_attribute_value import MarginAttributeValueCreate, MarginAttributeValueRead
from app.services.margins.schemas.margin_slab import MarginSlabCreate, MarginSlabRead
from app.services.margins.schemas.create_margin_attributes_and_slabs import CreateMarginAttributesAndSlabsRequest


class CreateMarginAttributesAndSlabs(AsyncBaseCommand):
    def __init__(self, request_dto: CreateMarginAttributesAndSlabsRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.margin_repo = MarginRepository(db_session)
        self.margin_attribute_repo = MarginAttributeRepository(db_session)
        self.margin_attribute_value_repo = MarginAttributeValueRepository(db_session)
        self.margin_slab_repo = MarginSlabRepository(db_session)

    async def execute(self) -> list[MarginAttributeRead]:
        created_margin_attributes = []

        for margin_attribute_data in self.request_dto.margin_attributes:
            # Create margin attribute (exclude margin_attribute_value from the dict)
            attribute_dict = margin_attribute_data.to_dict(exclude={"margin_attribute_value"})
            create_margin_attribute_dto = MarginAttributeCreate.model_validate(attribute_dict)
            created_margin_attribute = await self.margin_attribute_repo.create_margin_attribute(create_margin_attribute_dto)
            
            # Create margin attribute value (single value, one-to-one)
            created_margin_attribute_value = None
            created_slabs = []
            if margin_attribute_data.margin_attribute_value:
                # Extract slabs before creating value
                slabs_data = margin_attribute_data.margin_attribute_value.margin_slabs
                
                # Create margin attribute value (exclude slabs from the dict)
                value_dict = margin_attribute_data.margin_attribute_value.to_dict(exclude={"margin_slabs"})
                value_dict["margin_attribute_id"] = created_margin_attribute.id
                create_value_dto = MarginAttributeValueCreate.model_validate(value_dict)
                created_margin_attribute_value = await self.margin_attribute_value_repo.create_margin_attribute_value(create_value_dto)
                
                # Create slabs
                if slabs_data:
                    for slab_data in slabs_data:
                        slab_dict = slab_data.to_dict()
                        slab_dict["margin_attribute_id"] = created_margin_attribute.id
                        create_slab_dto = MarginSlabCreate.model_validate(slab_dict)
                        created_slab = await self.margin_slab_repo.create_margin_slab(create_slab_dto)
                        created_slabs.append(created_slab)
            
            # Construct response by updating the existing MarginAttributeRead with the value
            if created_margin_attribute_value:
                # Create a new dict with the attribute data and add the value
                attribute_dict = created_margin_attribute.model_dump()
                attribute_dict["margin_attribute_value"] = created_margin_attribute_value.model_dump()
                margin_attribute_read = MarginAttributeRead.model_validate(attribute_dict)
                for slab in created_slabs:
                    margin_attribute_read.margin_attribute_value.margin_slabs.append(slab)
            else:
                margin_attribute_read = created_margin_attribute
            created_margin_attributes.append(margin_attribute_read)

        # Update margin state to active after creating all attributes and slabs
        if created_margin_attributes:
            margin_id = self.request_dto.margin_attributes[0].margin_id
            margin = await self.margin_repo.find_by_id(margin_id)
            if margin:
                await self.margin_repo.update_columns(margin, state=MarginState.ACTIVE.value)

        return created_margin_attributes

