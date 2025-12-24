from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.charge_codes.schemas.list_tenant_charge_code_tags import (
    ListTenantChargeCodeTagsRequestDto,
    ListTenantChargeCodeTagsResponseDto,
)


class GetTenantChargeCodeTags(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantChargeCodeTagsRequestDto, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto

    async def execute(self) -> ListTenantChargeCodeTagsResponseDto:
        unnested_subquery = (
            select(func.unnest(TenantChargeCode.tags).label("tag"))
            .select_from(TenantChargeCode)
            .where(TenantChargeCode.tags.isnot(None))  # Skip rows with null tags
            .subquery()
        )

        base_query = select(unnested_subquery.c.tag).where(unnested_subquery.c.tag.isnot(None))

        if self.request_dto.filters and self.request_dto.filters.search_query:
            search_pattern = f"%{self.request_dto.filters.search_query}%"
            base_query = base_query.where(unnested_subquery.c.tag.ilike(search_pattern))

        count_query = select(func.count(func.distinct(unnested_subquery.c.tag))).select_from(base_query.subquery())
        count_result = await self.db_session.execute(count_query)
        total_count = count_result.scalar() or 0

        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit

        query = (
            base_query
            .distinct()
            .order_by(unnested_subquery.c.tag)
            .limit(page_limit)
            .offset((page - 1) * page_limit)
        )

        result = await self.db_session.execute(query)
        tags = [{"tag": row[0]} for row in result.fetchall()]

        return ListTenantChargeCodeTagsResponseDto(
            data=tags,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )

