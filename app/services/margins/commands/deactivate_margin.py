from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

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
from app.services.margins.schemas.deactivate_margin import DeactivateMarginRequest, DeactivateMarginResponse
from app.constants.enums.margin_enums import MarginAttributeState, MarginAttributeValueState, MarginSlabState
from app.core.error_handler import AppValidationError

class DeactivateMargin(AsyncBaseCommand):
    def __init__(self, request_dto: DeactivateMarginRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.margin_repo = MarginRepository(db_session)
        self.margin_attribute_repo = MarginAttributeRepository(db_session)
        self.margin_attribute_value_repo = MarginAttributeValueRepository(db_session)
        self.margin_slab_repo = MarginSlabRepository(db_session)

    async def execute(self) -> DeactivateMarginResponse:
        query = select(Margin).where(Margin.id == self.request_dto.margin_id)
        result = await self.db_session.execute(query)
        margin = result.scalar_one_or_none()

        if not margin:
            raise AppDatabaseError(
                message="Margin not found",
                details={"margin_id": self.request_dto.margin_id}
            )

        if margin.state == MarginState.DISCONTINUED.value or margin.state == MarginState.INACTIVE.value:
            state_message = margin.state.capitalize()
            raise AppValidationError(
                message=f"Margin is already {state_message}",
                details={"margin_id": self.request_dto.margin_id}
            )

        updated_margin = await self.margin_repo.mark_as_discontinued(margin=margin)

        query = select(MarginAttribute).where(
            MarginAttribute.margin_id == self.request_dto.margin_id, 
            MarginAttribute.state == MarginAttributeState.ACTIVE.value
        )
        result = await self.db_session.execute(query)
        margin_attributes = result.scalars().all()

        for margin_attribute in margin_attributes:
            await self.margin_attribute_repo.mark_as_discontinued(margin_attribute=margin_attribute)
            
            value_query = select(MarginAttributeValue).where(
                MarginAttributeValue.margin_attribute_id == margin_attribute.id,
                MarginAttributeValue.state == MarginAttributeValueState.ACTIVE.value
            )
            value_result = await self.db_session.execute(value_query)
            margin_attribute_value = value_result.scalar_one_or_none()
            
            if margin_attribute_value:
                await self.margin_attribute_value_repo.mark_as_discontinued(margin_attribute_value=margin_attribute_value)
            
            slabs_query = select(MarginSlab).where(
                MarginSlab.margin_attribute_id == margin_attribute.id,
                MarginSlab.state == MarginSlabState.ACTIVE.value
            )
            slabs_result = await self.db_session.execute(slabs_query)
            margin_slabs = slabs_result.scalars().all()
            
            for margin_slab in margin_slabs:
                await self.margin_slab_repo.mark_as_discontinued(margin_slab=margin_slab)


        return DeactivateMarginResponse(id=updated_margin.id, message="Margin deactivated successfully")

