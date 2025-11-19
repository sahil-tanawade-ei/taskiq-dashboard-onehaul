from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, func
from starlette.requests import Request
from app.constants.enums.commodity_enums import TenantCommodityMappingSelectionState, TenantCommodityState
from app.services.commodities.models.tenant_commodity_mapping import TenantCommodityMapping
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.schemas.list_tenant_commodity_group_mapping_edit import (
    ListTenantCommodityGroupMappingsEditRequestDto,
    ListTenantCommodityGroupMappingsEditResponseDto,
    ListTenantCommodityGroupMappingsEditRead,
    DirectFilterFields,
    IndirectFilterFields,
)
from app.services.commodities.repositories.tenant_commodity_repository import TenantCommodityRepository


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
        self.mapping_repo = TenantCommodityRepository(db_session)
        self.current_entity_id = request.state.current_tenant_entity_id

    async def _counts_for_commodity(self, commodity: TenantCommodity, group_id: int) -> tuple[int, int]:
        q_total = None
        section = commodity.section or None
        chapter = commodity.chapter or None
        heading = commodity.heading or None
        subheading = commodity.sub_heading or None

        if section and not chapter and not heading and not subheading:
            q_total = select(func.count(TenantCommodity.id)).where(TenantCommodity.section == section)
        elif section and chapter and not heading and not subheading:
            q_total = select(func.count(TenantCommodity.id)).where(
                TenantCommodity.section == section,
                TenantCommodity.chapter == chapter
            )
        elif section and chapter and heading and not subheading:
            q_total = select(func.count(TenantCommodity.id)).where(
                TenantCommodity.section == section,
                TenantCommodity.chapter == chapter,
                TenantCommodity.heading == heading
            )
        else:
            q_total = select(func.count(TenantCommodity.id)).where(TenantCommodity.id == commodity.id)

        total_res = await self.repo.execute_query(q_total)
        total_count = int(total_res[0]) if total_res else 0

        if section and not chapter and not heading and not subheading:
            q_mapped = (
                select(func.count(TenantCommodityMapping.id))
                .select_from(TenantCommodityMapping)
                .join(TenantCommodity, TenantCommodity.id == TenantCommodityMapping.child_tenant_commodity_id)
                .where(
                    and_(
                        TenantCommodity.section == section,
                        TenantCommodityMapping.tenant_commodity_group_id == group_id,
                        TenantCommodityMapping.state == TenantCommodityState.ACTIVE.value,
                        TenantCommodityMapping.is_deleted == False,
                    )
                )
            )
        elif section and chapter and not heading and not subheading:
            q_mapped = (
                select(func.count(TenantCommodityMapping.id))
                .select_from(TenantCommodityMapping)
                .join(TenantCommodity, TenantCommodity.id == TenantCommodityMapping.child_tenant_commodity_id)
                .where(
                    and_(
                        TenantCommodity.section == section,
                        TenantCommodity.chapter == chapter,
                        TenantCommodityMapping.tenant_commodity_group_id == group_id,
                        TenantCommodityMapping.state == TenantCommodityState.ACTIVE.value,
                        TenantCommodityMapping.is_deleted == False,
                    )
                )
            )
        elif section and chapter and heading and not subheading:
            q_mapped = (
                select(func.count(TenantCommodityMapping.id))
                .select_from(TenantCommodityMapping)
                .join(TenantCommodity, TenantCommodity.id == TenantCommodityMapping.child_tenant_commodity_id)
                .where(
                    and_(
                        TenantCommodity.section == section,
                        TenantCommodity.chapter == chapter,
                        TenantCommodity.heading == heading,
                        TenantCommodityMapping.tenant_commodity_group_id == group_id,
                        TenantCommodityMapping.state == TenantCommodityState.ACTIVE.value,
                        TenantCommodityMapping.is_deleted == False,
                    )
                )
            )
        else:
            q_mapped = (
                select(func.count(TenantCommodityMapping.id))
                .where(
                    and_(
                        TenantCommodityMapping.child_tenant_commodity_id == commodity.id,
                        TenantCommodityMapping.tenant_commodity_group_id == group_id,
                        TenantCommodityMapping.state == TenantCommodityState.ACTIVE.value,
                        TenantCommodityMapping.is_deleted == False,
                    )
                )
            )

        mapped_res = await self.mapping_repo.execute_query(q_mapped)
        mapped_count = int(mapped_res[0]) if mapped_res else 0

        return total_count, mapped_count

    async def execute(self) -> ListTenantCommodityGroupMappingsEditResponseDto:
        group_id = self.request_dto.id or None
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by or "created_at"
        sort_order = self.request_dto.sort_order or "desc"

        on_clause = and_(
            TenantCommodityMapping.child_tenant_commodity_id == TenantCommodity.id,
            TenantCommodityMapping.tenant_commodity_group_id == group_id,
            TenantCommodityMapping.is_deleted == False,
        )

        query = select(TenantCommodity).outerjoin(TenantCommodityMapping, on_clause)

        query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())
        query = self.repo.apply_sorting(query, sort_by, sort_order)

        total_count = await self.repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        result = await self.repo.execute_query(query)
        
        enriched_commodities: list[dict] = []
        for commodity in result:
            total_children, mapped_children = await self._counts_for_commodity(commodity, group_id)
            if mapped_children == 0:
                display_state = None
            elif mapped_children < total_children:
                display_state = TenantCommodityMappingSelectionState.PARTIALLY_SELECTED
            else:
                display_state = TenantCommodityMappingSelectionState.ALL_SELECTED

            response = ListTenantCommodityGroupMappingsEditRead.model_validate(commodity)
            response_dump = response.model_dump()
            response_dump["display_state"] = display_state
            enriched_commodities.append(response_dump)

        return ListTenantCommodityGroupMappingsEditResponseDto(
            data=[ListTenantCommodityGroupMappingsEditRead.model_validate(e) for e in enriched_commodities],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
