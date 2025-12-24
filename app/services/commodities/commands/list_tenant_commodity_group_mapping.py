from sqlalchemy import and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from starlette.requests import Request

from app.constants.enums.commodity_enums import TenantCommodityState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.services.commodities.models.tenant_commodity_mapping import TenantCommodityMapping
from app.services.commodities.repositories.commodity_group_repository import (
    CommodityGroupRepository,
)
from app.services.commodities.repositories.tenant_commodity_repository import (
    TenantCommodityRepository,
)
from app.services.commodities.schemas.list_tenant_commodity_group_mapping import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantCommodityGroupMappingsRead,
    ListTenantCommodityGroupMappingsRequestDto,
    ListTenantCommodityGroupMappingsResponseDto,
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
        self.commodity_group_repo = CommodityGroupRepository(db_session)
        self.current_entity_id = request.state.current_tenant_entity_id

    async def execute(self) -> ListTenantCommodityGroupMappingsResponseDto:
        group_id = self.request_dto.id or None
        commodity_id = self.request_dto.commodity_id or None
        
        if group_id is None and commodity_id is None:
            raise AppValidationError(message="Commodity Group ID or Commodity ID is required.")
        
        if commodity_id:
            group_info = await self.commodity_group_repo.find_by('tenant_commodity_id', commodity_id)
            group_id = group_info.id if group_info else None
            
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by or "created_at"
        sort_order = self.request_dto.sort_order or "desc"

        base_conditions = [and_(
            TenantCommodityMapping.is_deleted == False, 
            TenantCommodityMapping.tenant_commodity_group_id == group_id,
            TenantCommodityMapping.state == TenantCommodityState.ACTIVE.value,
            )]
        base_join_condition = TenantCommodityMapping.child_tenant_commodity_id == TenantCommodity.id

        query = (
            select(TenantCommodity)
            .join(TenantCommodityMapping, base_join_condition)
            .where(and_(*base_conditions))
        )

        query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())
        query = self.repo.apply_sorting(query, sort_by, sort_order)

        total_count = await self.repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        result = await self.repo.execute_query(query)

        return ListTenantCommodityGroupMappingsResponseDto(
            data=[ListTenantCommodityGroupMappingsRead.model_validate(commodity) for commodity in result],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
