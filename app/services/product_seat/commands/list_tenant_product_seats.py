from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.extensions.base_command import BaseCommand
from app.services.product_seat.models.tenant_product_seat import TenantProductSeat
from app.services.product_seat.repositories.tenant_product_seat_repository import (
    TenantProductSeatRepository,
)
from app.services.product_seat.schema.list_tenant_product_seats_schema import (
    AllowedFilterFields,
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantProductSeatsRequestDto,
    ListTenantProductSeatsResponseDto,
)


class ListTenantProductSeats(BaseCommand):
    def __init__(self, request: Request, request_dto: ListTenantProductSeatsRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.request = request
        self.tenant_product_seat_repo = TenantProductSeatRepository(self.db_session)

    async def execute(self) -> ListTenantProductSeatsResponseDto:
        if self.request_dto.filters is None:
            self.request_dto.filters = AllowedFilterFields()

        filters = self.request_dto.filters
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(TenantProductSeat)

        query = self.tenant_product_seat_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.tenant_product_seat_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.tenant_product_seat_repo.find_total_count_by_query(query=query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.tenant_product_seat_repo.apply_sorting(query, sort_by, sort_order)

        tenant_product_seats = await self.tenant_product_seat_repo.execute_query(query=query)

        # Serialize the data
        serialized_data = []
        for seat in tenant_product_seats:
            serialized_data.append({
                "id": seat.id,
                "name": seat.name,
                "created_at": seat.created_at,
                "updated_at": seat.updated_at
            })

        return ListTenantProductSeatsResponseDto(
            data=serialized_data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )
