from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.extensions.base_command import AsyncBaseCommand
from app.services.containers.models.tenant_container import TenantContainer
from app.services.containers.repositories.tenant_container_repository import (
    TenantContainerRepository,
)
from app.services.containers.schemas.list_tenant_containers import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantContainersRequestDto,
    ListTenantContainersResponseDto,
)
from app.services.containers.schemas.tenant_container import TenantContainerRead


class ListTenantContainers(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantContainersRequestDto, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.tenant_container_repo = TenantContainerRepository(db_session=db_session)

    async def execute(self) -> ListTenantContainersResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(TenantContainer)

        query = self.tenant_container_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.tenant_container_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.tenant_container_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.tenant_container_repo.apply_sorting(query, sort_by, sort_order)

        tenant_containers = await self.tenant_container_repo.execute_query(query=query)

        return ListTenantContainersResponseDto(
            data=[TenantContainerRead.model_validate(container) for container in tenant_containers],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
