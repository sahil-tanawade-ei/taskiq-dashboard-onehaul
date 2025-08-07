from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.services.commodities.repositories.tenant_commodity_repository import (
    TenantCommodityRepository,
)
from app.services.commodities.schemas.list_tenant_commodities import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantCommoditiesRequestDto,
    ListTenantCommoditiesResponseDto,
)
from app.services.commodities.schemas.tenant_commodities import TenantCommodityRead


class ListTenantCommodities(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantCommoditiesRequestDto, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.tenant_commodity_repo = TenantCommodityRepository(db_session=db_session)

    async def execute(self) -> ListTenantCommoditiesResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(TenantCommodity)

        query = self.tenant_commodity_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.tenant_commodity_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.tenant_commodity_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.tenant_commodity_repo.apply_sorting(query, sort_by, sort_order)

        tenant_commodity = await self.tenant_commodity_repo.execute_query(query=query)

        return ListTenantCommoditiesResponseDto(
            data=[TenantCommodityRead.model_validate(commodity) for commodity in tenant_commodity],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
