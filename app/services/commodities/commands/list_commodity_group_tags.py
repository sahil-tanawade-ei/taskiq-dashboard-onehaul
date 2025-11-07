from sqlalchemy import select, func, distinct, literal_column, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select

from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.commodity_group_repository import CommodityGroupRepository
from app.services.commodities.models.tenant_commodity_groups import TenantCommodityGroups
from app.services.commodities.schemas.list_commodity_group_tags import (
    ListCommodityGroupTagsRequestDto,
    ListCommodityGroupTagsResponseDto,
    ListCommodityGroupTagsRead
)

class ListCommodityGroupTags(AsyncBaseCommand):
    def __init__(self, request_dto: ListCommodityGroupTagsRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.repo = CommodityGroupRepository(db_session=self.db_session)

    async def execute(self) -> ListCommodityGroupTagsResponseDto:
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit

        filters = self.request_dto.filters or {}
        search_query = filters.search_query if filters and filters.search_query else None
        term = f"%{search_query}%" if search_query else None
        
        from_clause = text("tenant_commodity_groups, unnest(tenant_commodity_groups.tags) AS tag")

        base = select(distinct(literal_column("tag")).label("tag")).select_from(from_clause)

        if term:
            base = base.where(literal_column("tag").ilike(term))

        query = base.order_by(literal_column("tag").asc()).offset((page - 1) * page_limit).limit(page_limit)

        count_subq = base.subquery()
        count_select = select(func.count()).select_from(count_subq)
        res_count = await self.db_session.execute(count_select)
        total_count = int(res_count.scalar() or 0)

        rows = await self.repo.execute_query(query)

        data = [ListCommodityGroupTagsRead.model_validate({"tag": t}) for t in rows]

        resp = ListCommodityGroupTagsResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
        return resp
