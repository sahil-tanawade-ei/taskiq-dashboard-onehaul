from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant_product_seat_mapping import TenantProductSeatMapping
from app.services.tenant.repositories.tenant_product_seat_mapping_repository import (
    TenantProductSeatMappingRepository,
)
from app.services.tenant.schemas.list_tenant_product_mapping_schema import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantProductMappingRequest,
    ListTenantProductMappingResponse,
)


class ListTenantProductMappings(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantProductMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.tenant_product_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)

    async def execute(self) -> ListTenantProductMappingResponse:
        query = select(TenantProductSeatMapping).options(
            selectinload(TenantProductSeatMapping.tenant_product_seat)
        )

        if self.request_dto.filters:
            query = self.tenant_product_mapping_repo.apply_direct_filter(
                query=query,
                filters=self.request_dto.filters,
                allowed_fields=DirectFilterFields.model_fields.keys()
            )

            query = self.tenant_product_mapping_repo.apply_indirect_filter(
                query=query,
                filters=self.request_dto.filters,
                allowed_fields=IndirectFilterFields.model_fields.keys()
            )

        total_count = await self.tenant_product_mapping_repo.find_total_count_by_query(query=query)

        query = self.tenant_product_mapping_repo.apply_sorting(
            query,
            self.request_dto.sort_by,
            self.request_dto.sort_order
        )

        tenant_product_mappings = await self.tenant_product_mapping_repo.execute_query(query=query)

        return ListTenantProductMappingResponse(
            data=tenant_product_mappings,
            total_count=total_count,
            total_pages=((total_count + self.request_dto.page_limit - 1) // self.request_dto.page_limit),
            page=self.request_dto.page,
            page_limit=self.request_dto.page_limit,
        )
