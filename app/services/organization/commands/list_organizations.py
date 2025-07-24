from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.organization.models.organization import Organization
from app.services.organization.repositories.organization_repository import OrganizationRepository
from app.services.organization.schemas.list_organizations import (
    DirectFilterFields,
    IndirectFilterFields,
    ListOrganizationsRequestDto,
    ListOrganizationsResponseDto,
)

from app.services.organization.schemas.organization import ReadOrganizationModal

class ListOrganizations(BaseCommand):
    def __init__(self, request_dto: ListOrganizationsRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.organization_repo = OrganizationRepository(self.db_session)

    async def execute(self) -> ListOrganizationsResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit

        query = select(Organization)

        query = self.organization_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )
        query = self.organization_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.organization_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        organizations = await self.organization_repo.execute_query(query=query)

        return ListOrganizationsResponseDto(
            data= [ReadOrganizationModal.model_validate(organization).model_dump() for organization in organizations ],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )
