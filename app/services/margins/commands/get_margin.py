from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, with_loader_criteria
from sqlalchemy.future import select

from app.constants.enums.margin_enums import MarginAttributeState, MarginAttributeValueState, MarginSlabState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.models.margin import Margin
from app.services.margins.models.margin_attribute import MarginAttribute
from app.services.margins.models.margin_attribute_value import MarginAttributeValue
from app.services.margins.models.margin_slab import MarginSlab
from app.services.margins.schemas.get_margin import GetMarginRequest, GetMarginResponse, MarginAttributeWithDetails
from app.services.margins.schemas.margin import MarginRead
from app.services.margins.schemas.margin_attribute_value import MarginAttributeValueRead
from app.services.margins.schemas.margin_slab import MarginSlabRead
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.users.schemas.user_schema import UserReadSummary
from app.services.currencies.schemas.tenant_currency import TenantCurrencyRead


class GetMargin(AsyncBaseCommand):
    def __init__(self, request_dto: GetMarginRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto

    async def execute(self) -> GetMarginResponse:
        margin_query = (
            select(Margin)
            .where(Margin.id == self.request_dto.id)
            .options(
                selectinload(Margin.added_by_user),
                selectinload(Margin.margin_attributes)
                .selectinload(MarginAttribute.margin_attribute_value),
                selectinload(Margin.margin_attributes)
                .selectinload(MarginAttribute.margin_slabs)
                .selectinload(MarginSlab.margin_currency_obj),
                selectinload(Margin.margin_attributes)
                .selectinload(MarginAttribute.margin_slabs)
                .selectinload(MarginSlab.slab_currency_obj),
                with_loader_criteria(
                    MarginAttribute,
                    MarginAttribute.state != MarginAttributeState.INACTIVE.value
                ),
                with_loader_criteria(
                    MarginAttributeValue,
                    MarginAttributeValue.state != MarginAttributeValueState.INACTIVE.value
                ),
                with_loader_criteria(
                    MarginSlab,
                    MarginSlab.state != MarginSlabState.INACTIVE.value
                )
            )
        )

        result = await self.db_session.execute(margin_query)
        margin = result.scalars().first()

        if not margin:
            raise AppDatabaseError(message="Margin not found", details={"id": self.request_dto.id})

        margin_dict = {
            "id": margin.id,
            "service_type": margin.service_type,
            "margin_type": margin.margin_type,
            "margin_applicability": margin.margin_applicability,
            "rate_type": margin.rate_type,
            "state": margin.state,
            "all_entities_selected": margin.all_entities_selected,
            "created_at": margin.created_at,
            "is_default": margin.is_default,
        }

        margin_attributes_with_details = []

        for attribute in margin.margin_attributes:
            attribute_value = None
            attribute_value_dict = None
            if attribute.margin_attribute_value:
                attribute_value = MarginAttributeValueRead.model_validate(attribute.margin_attribute_value)
                attribute_value_dict = attribute_value.to_dict()
                
                # Get slab_currency_detail from the first slab (all slabs share the same slab_currency)
                if attribute.margin_slabs:
                    first_slab = attribute.margin_slabs[0]
                    if first_slab.slab_currency_obj:
                        slab_currency_detail = TenantCurrencyRead.model_validate(first_slab.slab_currency_obj)
                        attribute_value_dict["slab_currency_detail"] = {
                            "id": slab_currency_detail.id,
                            "name": slab_currency_detail.name,
                            "alphabetic_code": slab_currency_detail.alphabetic_code,
                            "numeric_code": slab_currency_detail.numeric_code,
                            "symbol": slab_currency_detail.symbol,
                            "fractional_unit": slab_currency_detail.fractional_unit,
                            "entity_flag": slab_currency_detail.entity_flag,
                        }
                    else:
                        attribute_value_dict["slab_currency_detail"] = {}

            slabs = []
            for slab in attribute.margin_slabs:
                slab_dict = {
                    "id": slab.id,
                    "slab_type": slab.slab_type,
                    "slab_unit": slab.slab_unit,
                    "slab_lower_limit": slab.slab_lower_limit,
                    "slab_upper_limit": slab.slab_upper_limit,
                    "margin_type": slab.margin_type,
                    "margin_value": slab.margin_value,
                    "margin_min_value": slab.margin_min_value,
                    "margin_max_value": slab.margin_max_value,
                    "margin_currency": slab.margin_currency,  # This is now the string column value
                    "margin_currency_id": slab.margin_currency_id,
                    "state": slab.state,
                    "slab_level": slab.slab_level,
                    "slab_currency": slab.slab_currency,
                    "slab_currency_id": slab.slab_currency_id,
                }

                if slab.margin_currency_obj:
                    margin_currency_detail = TenantCurrencyRead.model_validate(slab.margin_currency_obj)
                    slab_dict["margin_currency_detail"] = {
                        "id": margin_currency_detail.id,
                        "name": margin_currency_detail.name,
                        "alphabetic_code": margin_currency_detail.alphabetic_code,
                        "numeric_code": margin_currency_detail.numeric_code,
                        "symbol": margin_currency_detail.symbol,
                        "fractional_unit": margin_currency_detail.fractional_unit,
                        "entity_flag": margin_currency_detail.entity_flag,
                    }
                else:
                    slab_dict["margin_currency_detail"] = {}

                slabs.append(MarginSlabRead.model_validate(slab_dict))

            attribute_dict = {
                "id": attribute.id,
                "state": attribute.state,
                "margin_slabs": slabs
            }
            if attribute_value_dict:
                attribute_dict["margin_attribute_value"] = attribute_value_dict

            margin_attribute_with_details = MarginAttributeWithDetails.model_validate(attribute_dict)
            margin_attributes_with_details.append(margin_attribute_with_details)

        margin_dict["margin_attributes"] = margin_attributes_with_details

        if margin.added_by_user:
            margin_dict["added_by_user"] = UserReadSummary.model_validate(margin.added_by_user).to_dict()
        else:
            margin_dict["added_by_user"] = {}

        if margin.rate_owning_tenant_entity_ids and not margin.all_entities_selected:
            entity_query = select(TenantEntity).where(
                TenantEntity.id.in_(margin.rate_owning_tenant_entity_ids)
            )
            entity_result = await self.db_session.execute(entity_query)
            entities = entity_result.scalars().all()

            entity_id_to_name = {entity.id: entity.short_name for entity in entities}

            margin_dict["rate_owning_tenant_entities"] = [
                {"id": entity_id, "name": entity_id_to_name.get(entity_id)}
                for entity_id in margin.rate_owning_tenant_entity_ids
                if entity_id_to_name.get(entity_id) is not None
            ]
        else:
            margin_dict["rate_owning_tenant_entities"] = []

        return GetMarginResponse.model_validate(margin_dict)

