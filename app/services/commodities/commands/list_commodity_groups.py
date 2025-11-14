from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, and_, or_, inspect
from starlette.requests import Request
from sqlalchemy.orm import selectinload
from app.constants.enums.commodity_enums import TenantCommodityGroupsState
from app.services.commodities.models.tenant_commodity_groups import TenantCommodityGroups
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
        self.current_entity_id = request.state.current_tenant_entity_id

    async def execute(self) -> ListCommodityGroupsResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        valid_states = [TenantCommodityGroupsState.ACTIVE.value, TenantCommodityGroupsState.DRAFT.value]

        base_conditions = [
            # TenantCommodityGroups.tenant_entity_id == int(self.current_entity_id),
            TenantCommodityGroups.is_deleted == False,
        ]

        query = (
            select(TenantCommodityGroups)
            .where(and_(*base_conditions))
            .options(
                selectinload(TenantCommodityGroups.added_by_user),
            )
        )
        breakpoint()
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


        mapping_counts = {}

        # if cluster_ids:
        #     count_q = (
        #         select(TenantLocationMapping.object_id, func.count().label("mapping_count"))
        #         .where(
        #             TenantLocationMapping.object_id.in_(cluster_ids),
        #             or_(
        #                 TenantLocationMapping.state.in_(valid_states),
        #                 and_(
        #                     TenantLocationMapping.parent_location_id.is_(None),
        #                     TenantLocationMapping.edit_state.in_(valid_states),
        #                 ),
        #             ),
        #         )
        #         .group_by(TenantLocationMapping.object_id)
        #     )
        #     res = await self.db_session.execute(count_q)
        #     for object_id, count in res.all():
        #         mapping_counts[int(object_id)] = int(count)

        data = []
        for commodity in commodity_groups:
            cols = {c.key: getattr(commodity, c.key) for c in inspect(commodity).mapper.columns}
            if getattr(commodity, "tenant_commodity", None) is not None:
                tc = inspect(commodity.tenant_commodity).mapper
                cols["tenant_commodity"] = {c.key: getattr(commodity.tenant_commodity, c.key) for c in tc.columns}
            cols["total_hs_codes"] = 0
            data.append(ListCommodityGroupsRead.model_validate(cols))

        return ListCommodityGroupsResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )