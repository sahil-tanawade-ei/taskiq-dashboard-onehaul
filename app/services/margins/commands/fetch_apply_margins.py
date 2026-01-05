from sqlalchemy import desc, exists
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload, with_loader_criteria

from app.constants.enums.margin_enums import (
    MarginAttributeState,
    MarginAttributeValueState,
    MarginSlabState,
    MarginState, ValueStructure,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.models import Margin, MarginAttributeValue, MarginSlab
from app.services.margins.models.margin_attribute import MarginAttribute
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.schemas.fetch_apply_margin import (
    FetchApplyMarginRequest,
    FetchApplyMarginResponse,
    MarginAttributeWithDetails,
)
from app.services.margins.schemas.margin_attribute_value import (
    MarginAttributeValueRead,
)
from app.services.margins.schemas.margin_slab import (
    MarginSlabRead,
)


class FetchApplyMargins(AsyncBaseCommand):
    def __init__(self, request_dto: FetchApplyMarginRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.margin_repo = MarginRepository(db_session)
        self.request_dto = request_dto

    async def execute(self)-> FetchApplyMarginResponse:
        margin_query = (
            select(Margin)
            .where(Margin.state == MarginState.ACTIVE.value)
            .where(Margin.margin_type == self.request_dto.margin_type)
            .where(
                exists(
                    select(1)
                    .select_from(MarginAttributeValue)
                    .join(MarginAttribute, MarginAttributeValue.margin_attribute_id == MarginAttribute.id)
                    .where(
                        MarginAttribute.margin_id == Margin.id,
                        MarginAttribute.state != MarginAttributeState.INACTIVE.value,
                        MarginAttributeValue.state == MarginAttributeValueState.ACTIVE.value,
                        MarginAttributeValue.value_structure == ValueStructure.FLAT.value,
                    )
                )
            )
            .options(
                selectinload(Margin.margin_attributes)
                .selectinload(MarginAttribute.margin_attribute_value),

                selectinload(Margin.margin_attributes)
                .selectinload(MarginAttribute.margin_slabs),

                # Filter inactive MarginAttributes
                with_loader_criteria(
                    MarginAttribute,
                    MarginAttribute.state != MarginAttributeState.INACTIVE.value,
                    include_aliases=True,
                ),

                with_loader_criteria(
                    MarginAttributeValue,
                    MarginAttributeValue.state == MarginAttributeValueState.ACTIVE.value,
                    include_aliases=True,
                ),

                with_loader_criteria(
                    MarginSlab,
                    MarginSlab.state == MarginSlabState.ACTIVE.value,
                    include_aliases=True,
                ),
                with_loader_criteria(
                    MarginAttributeValue,
                    MarginAttributeValue.value_structure == ValueStructure.FLAT.value,
                    include_aliases=True,
                ),
            ).order_by(desc(Margin.created_at)).limit(1)
        )

        results = await self.margin_repo.execute_query(margin_query)

        response = self.build_response(results)

        return response

    def build_response(self, results)->FetchApplyMarginResponse:
        if not results:
            raise AppValidationError("No active margin found for the given type")

        margin: Margin = results[0]

        attrs: list[MarginAttributeWithDetails] = []
        for attr in margin.margin_attributes or []:
            mav = None
            if attr.margin_attribute_value:
                mav_obj = attr.margin_attribute_value
                mav_dict = {
                    "id": mav_obj.id,
                    "value_structure": mav_obj.value_structure,
                    "tier_basis": mav_obj.tier_basis,
                    "value_expression": mav_obj.value_expression,
                    "percentage_base": mav_obj.percentage_base,
                    "applicable_services": mav_obj.applicable_services,
                    "distribution_method": mav_obj.distribution_method,
                    "state": mav_obj.state,
                }
                mav = MarginAttributeValueRead.model_validate(mav_dict)

            # Skip attributes that don't have a qualifying (FLAT) margin_attribute_value
            if mav is None:
                continue

            # Build margin_slabs
            slabs: list[MarginSlabRead] = []
            for slab_obj in attr.margin_slabs or []:
                slab_dict = {
                    "id": slab_obj.id,
                    "state": slab_obj.state,
                    "slab_type": slab_obj.slab_type,
                    "slab_unit": slab_obj.slab_unit,
                    "slab_lower_limit": slab_obj.slab_lower_limit,
                    "slab_upper_limit": slab_obj.slab_upper_limit,
                    "margin_type": slab_obj.margin_type,
                    "margin_value": slab_obj.margin_value,
                    "margin_min_value": slab_obj.margin_min_value,
                    "margin_max_value": slab_obj.margin_max_value,
                    "slab_level": slab_obj.slab_level,
                }
                slab_read = MarginSlabRead.model_validate(slab_dict)
                slabs.append(slab_read)

            attr_dict = {
                "id": attr.id,
                "state": attr.state,
                "margin_attribute_value": mav,
                "margin_slabs": slabs,
            }
            attr_read = MarginAttributeWithDetails.model_validate(attr_dict)
            attrs.append(attr_read)

        # Build top-level response
        resp_dict = {
            "id": margin.id,
            "service_type": margin.service_type,
            "margin_type": margin.margin_type,
            "margin_applicability": margin.margin_applicability,
            "rate_type": margin.rate_type,
            "state": margin.state,
            # Optional fields: attempt to include if present
            "added_by_user": None,
            "rate_owning_tenant_entities": None,
            "created_at": getattr(margin, "created_at", None),
            "all_entities_selected": margin.all_entities_selected,
            "is_default": margin.is_default,
            "margin_attributes": attrs,
        }

        return FetchApplyMarginResponse.model_validate(resp_dict)
