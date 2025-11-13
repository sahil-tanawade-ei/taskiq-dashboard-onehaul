from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from starlette.requests import Request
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
from app.services.commodities.repositories.tenant_commodity_repository import (
    TenantCommodityRepository,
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

        query = select(TenantCommodity, TenantCommodityMapping.display_state).outerjoin(
            TenantCommodityMapping, on_clause
        )

        query = self.repo.apply_direct_filter(
            query, filters, DirectFilterFields.model_fields.keys()
        )
        query = self.repo.apply_indirect_filter(
            query, filters, IndirectFilterFields.model_fields.keys()
        )
        query = self.repo.apply_sorting(query, sort_by, sort_order)

        total_count = await self.repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        result = await self.db_session.execute(query)
        rows = result.all()

        data = []
        for tenant_commodity, display_state in rows:
            commodity = ListTenantCommodityGroupMappingsEditRead.model_validate(tenant_commodity)
            commodity.display_state = display_state
            data.append(commodity)

        return ListTenantCommodityGroupMappingsEditResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
