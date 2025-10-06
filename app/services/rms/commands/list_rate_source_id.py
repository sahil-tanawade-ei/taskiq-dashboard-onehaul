from sqlalchemy import and_, func, Select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.constants.enums.rms_enums import RateDetailState
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.models.rate_detail import RateDetail

from app.services.rms.repositories.rate_detail_repository import (
    RateDetailRepository,
)
from app.services.rms.schemas.list_rate_source_id import (
    DirectFilterFields,
    IndirectFilterFields,
    ListRateSourceIDRead,
    ListRateSourceIDRequest,
    ListRateSourceIDResponse,
)


class ListRateSourceID(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: ListRateSourceIDRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = RateDetailRepository(db_session=db_session)
        self.current_entity_id = request.state.current_tenant_entity_id

    async def execute(self) -> ListRateSourceIDResponse:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order
        
        base_conditions = [
            RateDetail.procuring_entity_id == int(self.current_entity_id),
            RateDetail.state == RateDetailState.ACTIVE.value,
        ]
        
        query = (
            select(RateDetail.rate_source_id.label("rate_source_id"))
            .where(and_(*base_conditions))
            .order_by(RateDetail.rate_source_id)
        )

        query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())
        
        total_count = await self.get_total_count(query=query)
        
        query = query.distinct(RateDetail.rate_source_id)
        query = self.repo.apply_sorting(query, sort_by, sort_order)
        query = query.offset((page - 1) * page_limit).limit(page_limit)
        
        result = await self.db_session.execute(query)
        mappings = result.mappings().all() 
        
        return ListRateSourceIDResponse(
            data=[ListRateSourceIDRead.model_validate(map) for map in mappings],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
        
    async def get_total_count(self, query) -> int:
        filtered_q = query
        subq = filtered_q.subquery()
        count_q = select(func.count(func.distinct(subq.c.rate_source_id))).select_from(subq)

        result = await self.db_session.execute(count_q)
        return int(result.scalar_one() or 0)