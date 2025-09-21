from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant_product_unit import TenantProductUnit
from app.services.tenant.repositories.tenant_product_unit_repository import (
    TenantProductUnitsRepository,
)
from app.services.tenant.schemas.list_tenant_product_units_schema import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantProductUnitsRequest,
    ListTenantProductUnitsResponse,
)


class ListTenantProductUnits(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantProductUnitsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.tenant_product_units_repo = TenantProductUnitsRepository(db_session=db_session)

    async def execute(self) -> ListTenantProductUnitsResponse:
        query = select(TenantProductUnit).options(
            selectinload(TenantProductUnit.tenant_product_seat)
        )

        if self.request_dto.filters:
            query = self.tenant_product_units_repo.apply_direct_filter(
                query=query,
                filters=self.request_dto.filters,
                allowed_fields=DirectFilterFields.model_fields.keys()
            )

            query = self.tenant_product_units_repo.apply_indirect_filter(
                query=query,
                filters=self.request_dto.filters,
                allowed_fields=IndirectFilterFields.model_fields.keys()
            )

        total_count = await self.tenant_product_units_repo.find_total_count_by_query(query=query)

        query = self.tenant_product_units_repo.apply_sorting(
            query,
            self.request_dto.sort_by,
            self.request_dto.sort_order
        )

        # Apply pagination
        query = query.limit(self.request_dto.page_limit).offset(
            (self.request_dto.page - 1) * self.request_dto.page_limit
        )

        tenant_product_units = await self.tenant_product_units_repo.execute_query(query=query)

        return ListTenantProductUnitsResponse(
            data=tenant_product_units,
            total_count=total_count,
            total_pages=((total_count + self.request_dto.page_limit - 1) // self.request_dto.page_limit),
            page=self.request_dto.page,
            page_limit=self.request_dto.page_limit,
        )
