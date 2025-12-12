from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.commands.list_tenant_entities import ListTenantEntities
from app.services.tenant.schemas.list_tenant_entities import ListTenantEntitiesRequestDto
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.schemas.list_tenant_entities_for_margins import (
    ListTenantEntitiesForMarginsRequestDto,
    ListTenantEntitiesForMarginsResponseDto,
)


class ListTenantEntitiesForMargins(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantEntitiesForMarginsRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.margin_repo = MarginRepository(db_session=db_session)

    async def execute(self) -> ListTenantEntitiesForMarginsResponseDto:
        list_tenant_entities_request = ListTenantEntitiesRequestDto(
            filters=self.request_dto.filters,
            page=self.request_dto.page,
            page_limit=self.request_dto.page_limit,
            sort_by=self.request_dto.sort_by,
            sort_order=self.request_dto.sort_order,
            pagination_data_required=self.request_dto.pagination_data_required,
        )

        list_tenant_entities_command = ListTenantEntities(
            request_dto=list_tenant_entities_request,
            db_session=self.db_session
        )

        tenant_entities_response = await list_tenant_entities_command.execute()

        filters = self.request_dto.filters
        if not filters:
            raise ValueError("Filters are required for margin scope parameters")

        margin_type = filters.margin_type
        service_type = filters.service_type
        margin_applicability = filters.margin_applicability
        rate_type = filters.rate_type

        if margin_type is None or service_type is None or margin_applicability is None or rate_type is None:
            raise ValueError("margin_type, service_type, margin_applicability, and rate_type are required")

        tenant_entity_ids = []
        for entity in tenant_entities_response.data:
            entity_id = entity.get("id")
            if entity_id is not None:
                tenant_entity_ids.append(entity_id) 

        existing_margins = await self.margin_repo.find_existing_margin_by_scope(
            margin_type=margin_type,
            service_type=service_type,
            margin_applicability=margin_applicability,
            rate_type=rate_type,
            rate_owning_tenant_entity_ids=tenant_entity_ids,
            all_entities_selected=False
        )

        existing_tenant_entity_ids = set(entity_id for margin in existing_margins for entity_id in margin.rate_owning_tenant_entity_ids)

        enriched_data = []
        for entity in tenant_entities_response.data:
            entity_id = entity.get("id")
            existing_margin = entity_id in existing_tenant_entity_ids
            enriched_data.append({
                **entity,
                "margin_exists": existing_margin
            })

        return ListTenantEntitiesForMarginsResponseDto(
            data=enriched_data,
            total_count=tenant_entities_response.total_count,
            page=tenant_entities_response.page,
            page_limit=tenant_entities_response.page_limit,
            total_pages=tenant_entities_response.total_pages,
        )

