from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from starlette.requests import Request
from app.services.commodities.models.tenant_commodity_mapping import TenantCommodityMapping
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.schemas.list_tenant_commodity_group_mapping import (
    ListTenantCommodityGroupMappingsRequestDto,
    ListTenantCommodityGroupMappingsResponseDto,
    ListTenantCommodityGroupMappingsRead,
    DirectFilterFields,
    IndirectFilterFields,
)
from app.services.commodities.repositories.tenant_commodity_repository import (
    TenantCommodityRepository,
)


class ListTenantCommodityGroupMapping(AsyncBaseCommand):
    def __init__(
        self,
        request: Request,
        request_dto: ListTenantCommodityGroupMappingsRequestDto,
        db_session: AsyncSession,
    ):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = TenantCommodityRepository(db_session)
        self.current_entity_id = request.state.current_tenant_entity_id

    async def execute(self) -> ListTenantCommodityGroupMappingsResponseDto:
        group_id = self.request_dto.id or None
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by or "created_at"
        sort_order = self.request_dto.sort_order or "desc"

        base_conditions = [and_(TenantCommodityMapping.is_deleted == False, TenantCommodityMapping.tenant_commodity_group_id == group_id)]
        base_join_condition = TenantCommodityMapping.child_tenant_commodity_id == TenantCommodity.id

        query = (
            select(TenantCommodity, TenantCommodityMapping.display_state)
            .join(TenantCommodityMapping, base_join_condition)
            .where(and_(*base_conditions))
        )

        query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())
        query = self.repo.apply_sorting(query, sort_by, sort_order)

        total_count = await self.repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        result = await self.db_session.execute(query)
        rows = result.all()

        data = []
        for tenant_commodity, display_state in rows:
            commodity = ListTenantCommodityGroupMappingsRead.model_validate(tenant_commodity)
            commodity.display_state = display_state
            data.append(commodity)

        return ListTenantCommodityGroupMappingsResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
