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
from app.services.margins.schemas.margin_attribute_value import MarginAttributeValueUpdate
from app.services.margins.schemas.margin_slab import MarginSlabCreate
from app.services.margins.schemas.get_margin import MarginAttributeWithDetails
from app.services.margins.schemas.update_margin_attributes_and_slabs import UpdateMarginAttributesAndSlabsRequest
from app.core.error_handler import AppValidationError
from app.constants.enums.margin_enums import ValueStructure, MarginSlabType, MarginSlabMarginType
from app.constants.enums.margin_enums import ValueExpression
from app.constants.enums.margin_enums import TierBasis


class UpdateMarginAttributesAndSlabs(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateMarginAttributesAndSlabsRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.margin_attribute_repo = MarginAttributeRepository(db_session)
        self.margin_attribute_value_repo = MarginAttributeValueRepository(db_session)
        self.margin_slab_repo = MarginSlabRepository(db_session)

    async def execute(self) -> MarginAttributeWithDetails:
        margin_attribute_model = await self.margin_attribute_repo.find_by_id(self.request_dto.margin_attribute_id)
        
        if not margin_attribute_model:
            raise AppDatabaseError(
                message="Margin attribute not found",
                details={"margin_attribute_id": self.request_dto.margin_attribute_id}
            )

        updated_margin_attribute_value = None
        created_slabs = []

        margin_attribute_value_data = self.request_dto.margin_attribute_value

        if margin_attribute_value_data:
            slabs_data = margin_attribute_value_data.margin_slabs
            
            value_query = select(MarginAttributeValue).where(
                MarginAttributeValue.margin_attribute_id == self.request_dto.margin_attribute_id
            )
            result = await self.db_session.execute(value_query)
            existing_value = result.scalars().first()

            if not existing_value:
                raise AppDatabaseError(
                    message="Margin attribute value not found",
                    details={"margin_attribute_id": self.request_dto.margin_attribute_id}
                )

            value_dict = margin_attribute_value_data.to_dict(exclude={"margin_slabs", "id"})

            update_value_dto = MarginAttributeValueUpdate(
                id=existing_value.id,
                **{k: v for k, v in value_dict.items() if v is not None}
            )
            updated_margin_attribute_value = await self.margin_attribute_value_repo.update_margin_attribute_value(update_value_dto)

            # Mark all existing slabs as inactive in one query
            await self.margin_slab_repo.bulk_update_slabs_inactive(self.request_dto.margin_attribute_id)

            slab_type = None
            margin_type = None

            if margin_attribute_value_data.value_structure == ValueStructure.TIERED.value:
                slab_type = MarginSlabType.TIER.value
            elif margin_attribute_value_data.value_structure == ValueStructure.FLAT.value:
                slab_type = MarginSlabType.FLAT.value

            if margin_attribute_value_data.value_expression == ValueExpression.PERCENTAGE.value:
                margin_type = MarginSlabMarginType.PERCENTAGE.value
            elif margin_attribute_value_data.value_expression == ValueExpression.ABSOLUTE_VALUE.value:
                margin_type = MarginSlabMarginType.ABSOLUTE_VALUE.value

            slab_currency = margin_attribute_value_data.slab_currency
            slab_currency_id = margin_attribute_value_data.slab_currency_id

            if (margin_attribute_value_data.value_structure == ValueStructure.TIERED.value) and (margin_attribute_value_data.tier_basis == TierBasis.SHIPMENT_TOTAL.value or margin_attribute_value_data.tier_basis == TierBasis.PRIMARY_SERVICE_TOTAL.value) and (slab_currency is None or slab_currency_id is None):
                raise AppValidationError("Slab currency and slab currency id are required.")

            # Create new slabs
            if slabs_data:
                for slab_data in slabs_data:
                    slab_dict = slab_data.to_dict()
                    slab_dict["slab_type"] = slab_type
                    slab_dict["margin_type"] = margin_type
                    slab_dict["margin_attribute_id"] = self.request_dto.margin_attribute_id
                    slab_dict["slab_currency"] = slab_currency
                    slab_dict["slab_currency_id"] = slab_currency_id
                    create_slab_dto = MarginSlabCreate.model_validate(slab_dict)
                    created_slab = await self.margin_slab_repo.create_margin_slab(create_slab_dto)
                    created_slabs.append(created_slab)

        attribute_dict = {
            "id": margin_attribute_model.id,
            "state": margin_attribute_model.state,
            "margin_slabs": created_slabs
        }

        if updated_margin_attribute_value:
            attribute_dict["margin_attribute_value"] = updated_margin_attribute_value

        margin_attribute_with_details = MarginAttributeWithDetails.model_validate(attribute_dict)

        return margin_attribute_with_details

