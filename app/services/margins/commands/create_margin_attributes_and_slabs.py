from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.margin_enums import MarginState
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.repositories.margin_attribute_repository import MarginAttributeRepository
from app.services.margins.repositories.margin_attribute_value_repository import MarginAttributeValueRepository
from app.services.margins.repositories.margin_slab_repository import MarginSlabRepository
from app.services.margins.schemas.margin_attribute import MarginAttributeCreate
from app.services.margins.schemas.margin_attribute_value import MarginAttributeValueCreate
from app.services.margins.schemas.margin_slab import MarginSlabCreate
from app.services.margins.schemas.get_margin import MarginAttributeWithDetails
from app.services.margins.schemas.create_margin_attributes_and_slabs import CreateMarginAttributesAndSlabsRequest, CreateMarginAttributesAndSlabsResponse
from app.core.error_handler import AppValidationError
from app.constants.enums.margin_enums import ValueStructure
from app.constants.enums.margin_enums import MarginSlabType, MarginSlabMarginType
from app.constants.enums.margin_enums import ValueExpression
from app.constants.enums.margin_enums import TierBasis


class CreateMarginAttributesAndSlabs(AsyncBaseCommand):
    def __init__(self, request_dto: CreateMarginAttributesAndSlabsRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.margin_repo = MarginRepository(db_session)
        self.margin_attribute_repo = MarginAttributeRepository(db_session)
        self.margin_attribute_value_repo = MarginAttributeValueRepository(db_session)
        self.margin_slab_repo = MarginSlabRepository(db_session)

    async def execute(self) -> CreateMarginAttributesAndSlabsResponse:
        created_margin_attributes = []

        for margin_attribute_data in self.request_dto.margin_attributes:
            margin_attribute_value_data = margin_attribute_data.margin_attribute_value

            attribute_dict = margin_attribute_data.to_dict(exclude={"margin_attribute_value"})
            create_margin_attribute_dto = MarginAttributeCreate.model_validate(attribute_dict)
            created_margin_attribute = await self.margin_attribute_repo.create_margin_attribute(create_margin_attribute_dto)
            
            created_margin_attribute_value = None
            created_slabs = []

            slabs_data = margin_attribute_data.margin_attribute_value.margin_slabs

            value_dict = margin_attribute_data.margin_attribute_value.to_dict(exclude={"margin_slabs"})
            value_dict["margin_attribute_id"] = created_margin_attribute.id
            create_value_dto = MarginAttributeValueCreate.model_validate(value_dict)
            created_margin_attribute_value = await self.margin_attribute_value_repo.create_margin_attribute_value(create_value_dto)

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

            for slab_data in slabs_data:
                slab_dict = slab_data.to_dict()
                slab_dict["slab_type"] = slab_type
                slab_dict["margin_type"] = margin_type
                slab_dict["margin_attribute_id"] = created_margin_attribute.id
                slab_dict["slab_currency"] = slab_currency
                slab_dict["slab_currency_id"] = slab_currency_id
                create_slab_dto = MarginSlabCreate.model_validate(slab_dict)
                created_slab = await self.margin_slab_repo.create_margin_slab(create_slab_dto)
                created_slabs.append(created_slab)

            attribute_dict = {
                "id": created_margin_attribute.id,
                "state": created_margin_attribute.state,
                "margin_slabs": created_slabs
            }
            if created_margin_attribute_value:
                attribute_dict["margin_attribute_value"] = created_margin_attribute_value
            
            margin_attribute_with_details = MarginAttributeWithDetails.model_validate(attribute_dict)
            created_margin_attributes.append(margin_attribute_with_details)

        if created_margin_attributes:
            margin_id = self.request_dto.margin_attributes[0].margin_id
            margin = await self.margin_repo.find_by_id(margin_id)
            if margin:
                await self.margin_repo.update_columns(margin, state=MarginState.ACTIVE.value)

        return CreateMarginAttributesAndSlabsResponse(margin_attributes=created_margin_attributes)

