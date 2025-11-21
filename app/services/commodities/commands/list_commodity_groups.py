from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, and_, or_, inspect
from starlette.requests import Request
from sqlalchemy.orm import selectinload
from utility_app.constants.enums.commodity_enums import CommodityLevelMappings
from app.constants.enums.commodity_enums import TenantCommodityGroupsState
from app.services.commodities.models.tenant_commodity_groups import TenantCommodityGroups
from app.services.commodities.models.tenant_commodity_mapping import TenantCommodityMapping
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.schemas.list_commodity_groups import (
    ListCommodityGroupsRequestDto,
    ListCommodityGroupsResponseDto,
    ListCommodityGroupsRead,
    DirectFilterFields,
    IndirectFilterFields,
)
from app.services.commodities.repositories.commodity_group_repository import (
    CommodityGroupRepository,
)
from app.services.commodities.repositories.tenant_commodity_mapping_repository import (
    TenantCommodityMappingRepository,
)


class ListCommodityGroups(AsyncBaseCommand):
    def __init__(
        self,
        request: Request,
        request_dto: ListCommodityGroupsRequestDto,
        db_session: AsyncSession,
    ):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = CommodityGroupRepository(db_session)
        self.mapping_repo = TenantCommodityMappingRepository(db_session)
        self.current_tenant = request.state.current_tenant.id
        self.current_tenant_entity_id = request.state.current_tenant_entity_id

    async def execute(self) -> ListCommodityGroupsResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        valid_states = [TenantCommodityGroupsState.ACTIVE.value, TenantCommodityGroupsState.DRAFT.value]

        base_conditions = [
            TenantCommodityGroups.is_deleted == False,
            TenantCommodityGroups.tenant_id == int(self.current_tenant),
            TenantCommodityGroups.tenant_entity_id == int(self.current_tenant_entity_id)
        ]

        query = (
            select(TenantCommodityGroups)
            .where(and_(*base_conditions))
            .options(
                selectinload(TenantCommodityGroups.added_by_user),
                selectinload(TenantCommodityGroups.tenant_commodity)
            )
        )
        query = self.repo.apply_direct_filter(
            query, filters, DirectFilterFields.model_fields.keys()
        )
        query = self.repo.apply_indirect_filter(
            query, filters, IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.repo.find_total_count_by_query(query)
        query = query.offset((page - 1) * page_limit).limit(page_limit)
        query = self.repo.apply_sorting(query, sort_by, sort_order)
        commodity_groups = await self.repo.execute_query(query)
        group_ids = [g.id for g in commodity_groups if g.id is not None]
        mapping_counts = {}
        if group_ids:
            count_q = (
                select(
                    TenantCommodityMapping.tenant_commodity_group_id,
                    func.count().label("mapping_count"),
                )
                .select_from(TenantCommodityMapping)
                .join(
                    TenantCommodity,
                    TenantCommodity.id == TenantCommodityMapping.child_tenant_commodity_id,
                )
                .where(
                    TenantCommodityMapping.tenant_commodity_group_id.in_(group_ids),
                    TenantCommodityMapping.state == TenantCommodityGroupsState.ACTIVE.value,
                    TenantCommodity.level == CommodityLevelMappings.SUB_HEADING.value,
                )
                .group_by(TenantCommodityMapping.tenant_commodity_group_id)
            )
            res = await self.mapping_repo.execute_query_all(count_q)
            for group_id, cnt in res:
                mapping_counts[int(group_id)] = int(cnt)
        data = []
        for commodity in commodity_groups:
            cols = {c.key: getattr(commodity, c.key) for c in inspect(commodity).mapper.columns}
            if getattr(commodity, "tenant_commodity", None) is not None:
                tc = inspect(commodity.tenant_commodity).mapper
                cols["tenant_commodity"] = {c.key: getattr(commodity.tenant_commodity, c.key) for c in tc.columns}
            added_by = getattr(commodity, "added_by_user", None)
            if added_by is not None:
                try:
                    au_mapper = inspect(added_by).mapper
                    cols["added_by_user"] = {c.key: getattr(added_by, c.key) for c in au_mapper.columns}
                except Exception:
                    cols["added_by_user"] = {
                        "id": getattr(added_by, "id", None),
                        "name": getattr(added_by, "name", None),
                        "email": getattr(added_by, "email", None),
                    }
            else:
                cols["added_by_user"] = None
            cols["total_hs_codes"] = mapping_counts.get(getattr(commodity, "id", None), 0)
            data.append(ListCommodityGroupsRead.model_validate(cols))
        return ListCommodityGroupsResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )