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
        if sort_by or sort_order:
            query = self.tenant_container_repo.apply_sorting(query, sort_by, sort_order)

        tenant_containers = await self.tenant_container_repo.execute_query(query=query)
        
        data=[TenantContainerRead.model_validate(container) for container in tenant_containers]
        
        if self.request_dto.filters.utility_container_id and not (self.request_dto.sort_by or self.request_dto.sort_order):
            data=self._reorder_by_typesense(data=data, utility_id=self.request_dto.filters.utility_container_id)        
        
        typesense_pages = self.request_dto.typesense_pagination or []
        total_pages = 0
        if typesense_pages:
            total_count = typesense_pages.total_count
            page = typesense_pages.page
            page_limit = typesense_pages.page_limit
            total_pages = typesense_pages.total_pages
        
        return ListTenantContainersResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=total_pages or (total_count + page_limit - 1) // page_limit,
        )
    @staticmethod
    def _reorder_by_typesense(data: list, utility_id: list) -> list:
        if not data or not utility_id:
            return data
        if not isinstance(utility_id, list):
            utility_id = [utility_id]
        id_index_map = {str(id_): index for index, id_ in enumerate(utility_id)}
        return sorted(data, key=lambda x: id_index_map.get(str(x.utility_container_id), float('inf')))   

