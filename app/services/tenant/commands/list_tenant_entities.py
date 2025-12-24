from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.schemas.list_tenant_entities import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantEntitiesRequestDto,
    ListTenantEntitiesResponseDto,
)


class ListTenantEntities(BaseCommand):
    def __init__(self, request_dto: ListTenantEntitiesRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)

    async def execute(self) -> ListTenantEntitiesResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(TenantEntity)

        query = self.tenant_entity_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.tenant_entity_repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())

        total_count = await self.tenant_entity_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.tenant_entity_repo.apply_sorting(query, sort_by, sort_order)

        tenant_entities = await self.tenant_entity_repo.execute_query(query=query)

        return ListTenantEntitiesResponseDto(
            data=self._serialize_tenant_entities(tenant_entities),
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )

    @staticmethod
    def _serialize_tenant_entities(tenant_entities) -> list[dict[str, Any]]:
        return [
            {
                "id": tu.id,
                "short_name": tu.short_name,
                "legal_name": tu.legal_name,
                "state": tu.state
            }
            for tu in tenant_entities
        ]
