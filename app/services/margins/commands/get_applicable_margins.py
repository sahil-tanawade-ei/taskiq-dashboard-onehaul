from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload, with_loader_criteria

from app.constants.enums.margin_enums import (
    MarginApplicability,
    MarginAttributeState,
    MarginAttributeValueState,
    MarginSlabState,
    MarginState,
    MarginType,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.models import Margin, MarginAttributeValue, MarginSlab
from app.services.margins.models.margin_attribute import MarginAttribute
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.schemas.get_applicable_margins import (
    GetApplicableMarginsRequest,
    GetApplicableMarginsResponse,
    MarginAttributeWithDetails,
    MarginResponse,
)
from app.services.margins.schemas.margin_attribute_value import (
    MarginAttributeValueRead,
)
from app.services.margins.schemas.margin_slab import (
    MarginSlabRead,
)


class GetApplicableMargins(AsyncBaseCommand):
    def __init__(self, request_dto: GetApplicableMarginsRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.margin_repo = MarginRepository(db_session)
        self.request_dto = request_dto

    async def execute(self) -> GetApplicableMarginsResponse:
        service_type = self.request_dto.service_type
        rate_type = self.request_dto.rate_type
        margin_type = self.request_dto.margin_type
        tenant_entity_id = self.request_dto.tenant_entity_id

        base_query = (
            select(Margin)
            .where(Margin.service_type == service_type)
            .where(Margin.state == MarginState.ACTIVE.value)
            .where(Margin.rate_type == rate_type)
        )

        if margin_type == MarginType.BASE.value:
            margin = await self._get_base_margin(base_query, tenant_entity_id)
        elif margin_type == MarginType.GENERAL.value:
            margin = await self._get_general_margin(base_query, tenant_entity_id)
        else:
            margin = None

        if margin:
            margin = await self._load_margin_with_relationships(margin.id)

        margin_response = self.build_response([margin]) if margin else None

        response = GetApplicableMarginsResponse(
            margin=margin_response,
        )

        return response

    async def _get_margin_by_applicability(
        self, 
        base_query,
        tenant_entity_id: int | None,
        margin_type: str, 
        margin_applicability: str,
        is_default: bool | None = None,
        all_entities_selected: bool | None = None
    ) -> Margin | None:
        query = (
            base_query
            .where(Margin.margin_type == margin_type)
            .where(Margin.margin_applicability == margin_applicability)
        )

        if is_default is not None:
            query = query.where(Margin.is_default == is_default)

        if tenant_entity_id is not None:
            query = query.where(Margin.rate_owning_tenant_entity_ids.any(tenant_entity_id))

        if all_entities_selected is not None: 
            query = query.where(Margin.all_entities_selected == all_entities_selected)

        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def _get_base_margin(self, base_query, tenant_entity_id) -> Margin | None:
        margin_type = MarginType.BASE.value

        # 1. Check for override
        override_margin = await self._get_margin_by_applicability(
            base_query,
            tenant_entity_id,
            margin_type,
            MarginApplicability.OVERRIDE.value
        )
        if override_margin:
            return override_margin

        # 2. Check for All Entities Selected in override margin
        all_entities_override_margin = await self._get_margin_by_applicability(
            base_query,
            None,
            margin_type,
            MarginApplicability.OVERRIDE.value,
            is_default=False,
            all_entities_selected=True
        )
        if all_entities_override_margin:
            return all_entities_override_margin

        # 3. Check for fallback with entity_id which is not default
        fallback_margin = await self._get_margin_by_applicability(
            base_query,
            tenant_entity_id,
            margin_type,
            MarginApplicability.FALLBACK.value
        )
        if fallback_margin:
            return fallback_margin

        # 4. Check for fallback default (always exists)
        fallback_default_margin = await self._get_margin_by_applicability(
            base_query,
            None,
            margin_type,
            MarginApplicability.FALLBACK.value,
            is_default=True,
            all_entities_selected=True
        )

        return fallback_default_margin

    async def _get_general_margin(self, base_query, tenant_entity_id) -> Margin | None:
        margin_type = MarginType.GENERAL.value

        # 1. Check for override
        override_margin = await self._get_margin_by_applicability(
            base_query,
            tenant_entity_id,
            margin_type,
            MarginApplicability.OVERRIDE.value
        )
        if override_margin:
            return override_margin

        # 2. Check for fallback with entity_id
        fallback_margin = await self._get_margin_by_applicability(
            base_query,
            tenant_entity_id,
            margin_type,
            MarginApplicability.FALLBACK.value
        )
        if fallback_margin:
            return fallback_margin

        # 3. No default for general margin
        return None

    async def _load_margin_with_relationships(self, margin_id: int) -> Margin:
        """Load margin with all its relationships (attributes, attribute values, and slabs)"""
        query = (
            select(Margin)
            .where(Margin.id == margin_id)
            .options(
                selectinload(Margin.margin_attributes)
                .selectinload(MarginAttribute.margin_attribute_value),
                selectinload(Margin.margin_attributes)
                .selectinload(MarginAttribute.margin_slabs),
                with_loader_criteria(
                    MarginAttribute,
                    MarginAttribute.state != MarginAttributeState.INACTIVE.value,
                    include_aliases=True,
                ),
                with_loader_criteria(
                    MarginAttributeValue,
                    MarginAttributeValue.state != MarginAttributeValueState.INACTIVE.value,
                    include_aliases=True,
                ),
                with_loader_criteria(
                    MarginSlab,
                    MarginSlab.state != MarginSlabState.INACTIVE.value,
                    include_aliases=True,
                ),
            )
        )
        result = await self.db_session.execute(query)
        margin = result.scalar_one()
        return margin

    def build_response(self, results) -> MarginResponse:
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
                # Validate via schema (handles enum conversions)
                mav = MarginAttributeValueRead.model_validate(mav_dict)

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
                    "margin_currency": slab_obj.margin_currency,
                    "slab_currency": slab_obj.slab_currency,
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

        return MarginResponse.model_validate(resp_dict)
