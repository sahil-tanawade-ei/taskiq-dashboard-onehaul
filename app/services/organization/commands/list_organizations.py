from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization import Organization
from app.services.organization.repositories.organization_repository import OrganizationRepository
from app.services.organization.schemas.list_organizations import (
    DirectFilterFields,
    IndirectFilterFields,
    ListOrganizationsRequestDto,
    ListOrganizationsResponseDto,
)
from app.services.organization.schemas.organization import OrganizationRead


class ListOrganizations(AsyncBaseCommand):
    def __init__(self, request_dto: ListOrganizationsRequestDto, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.organization_repo = OrganizationRepository(db_session=db_session)

    async def execute(self) -> ListOrganizationsResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(Organization)

        query = self.organization_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.organization_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.organization_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.organization_repo.apply_sorting(query, sort_by, sort_order)

        organizations = await self.organization_repo.execute_query(query=query)

        return ListOrganizationsResponseDto(
            data=[OrganizationRead.model_validate(organization) for organization in organizations],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )
