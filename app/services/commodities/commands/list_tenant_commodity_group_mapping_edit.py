from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.commodity_enums import (
    TenantCommodityMappingSelectionState,
    TenantCommodityState,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.services.commodities.models.tenant_commodity_mapping import TenantCommodityMapping
from app.services.commodities.repositories.tenant_commodity_repository import (
    TenantCommodityRepository,
)
from app.services.commodities.schemas.list_tenant_commodity_group_mapping_edit import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantCommodityGroupMappingsEditRead,
    ListTenantCommodityGroupMappingsEditRequestDto,
    ListTenantCommodityGroupMappingsEditResponseDto,
)


class ListTenantCommodityGroupEditMapping(AsyncBaseCommand):
    def __init__(
        self,
        request: Request,
        request_dto: ListTenantCommodityGroupMappingsEditRequestDto,
        db_session: AsyncSession,
    ):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = TenantCommodityRepository(db_session)
        self.current_entity_id = request.state.current_tenant_entity_id

    def _commodity_filters(self, commodity: TenantCommodity) -> list:
        filters = []
        if commodity.section:
            filters.append(TenantCommodity.section == commodity.section)
        if commodity.chapter:
            filters.append(TenantCommodity.chapter == commodity.chapter)
        if commodity.heading:
            filters.append(TenantCommodity.heading == commodity.heading)
        if commodity.sub_heading:
            filters.append(TenantCommodity.sub_heading == commodity.sub_heading)
        return filters

    async def _counts_for_commodity(self, commodity: TenantCommodity, group_id: int) -> tuple[int, int]:
        total_filters = self._commodity_filters(commodity)
        q_total = select(func.count(TenantCommodity.id)).where(and_(*total_filters))

        total_result = await self.repo.execute_query(q_total)
        total_count = total_result[0] if total_result else 0

        # Mapped count: same filters but join + group filter
        mapped_filters = total_filters + [
            TenantCommodityMapping.tenant_commodity_group_id == group_id,
            TenantCommodityMapping.state == TenantCommodityState.ACTIVE.value,
            TenantCommodityMapping.is_deleted == False,
        ]

        q_mapped = (
            select(func.count(TenantCommodityMapping.id))
            .select_from(TenantCommodityMapping)
            .join(
                TenantCommodity,
                TenantCommodity.id == TenantCommodityMapping.child_tenant_commodity_id,
            )
            .where(and_(*mapped_filters))
        )

        mapped_result = await self.repo.execute_query(q_mapped)
        mapped_count = mapped_result[0] if mapped_result else 0

        return int(total_count), int(mapped_count)

    async def execute(self) -> ListTenantCommodityGroupMappingsEditResponseDto:
        group_id = self.request_dto.id
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by or "created_at"
        sort_order = self.request_dto.sort_order or "desc"

        join_condition = and_(
            TenantCommodityMapping.child_tenant_commodity_id == TenantCommodity.id,
            TenantCommodityMapping.tenant_commodity_group_id == group_id,
            TenantCommodityMapping.is_deleted == False,
        )

        query = select(TenantCommodity).outerjoin(TenantCommodityMapping, join_condition)
        query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())
        query = self.repo.apply_sorting(query, sort_by, sort_order)

        total_count = await self.repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)
        result = await self.repo.execute_query(query)

        enriched = []
        for commodity in result:
            total_children, mapped_children = await self._counts_for_commodity(commodity, group_id)

            if mapped_children == 0:
                display_state = None
            elif mapped_children < total_children:
                display_state = TenantCommodityMappingSelectionState.PARTIALLY_SELECTED
            else:
                display_state = TenantCommodityMappingSelectionState.ALL_SELECTED

            data = ListTenantCommodityGroupMappingsEditRead.model_validate(commodity).model_dump()
            data["display_state"] = display_state
            enriched.append(data)

        return ListTenantCommodityGroupMappingsEditResponseDto(
            data=[ListTenantCommodityGroupMappingsEditRead.model_validate(e) for e in enriched],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
