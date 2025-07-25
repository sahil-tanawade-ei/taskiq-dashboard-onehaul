from pygments.lexer import include
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.organization_user import ReadOrganizationUserModal
from app.services.organization.repositories.organization_user_repository import OrganizationUserRepository
from app.services.organization.schemas.list_organization_users import (
    DirectFilterFields,
    IndirectFilterFields,
    ListOrganizationUsersRequestDto,
    ListOrganizationUsersResponseDto,
)


class ListOrganizationUsers(BaseCommand):
    def __init__(self, request_dto: ListOrganizationUsersRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.organization_user_repo = OrganizationUserRepository(self.db_session)

    async def execute(self) -> ListOrganizationUsersResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit

        query = select(OrganizationUser)

        query = self.organization_user_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )
        query = self.organization_user_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        # include_entities = self.request_dto.include_entities or []
        # if include_entities:
        #
        #     for entity in include_entities:
        #         query = await self.organization_user_repo.include_entity(query, entity)

        total_count = await self.organization_user_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        organization_users = await self.organization_user_repo.execute_query(query=query)

        return ListOrganizationUsersResponseDto(
            data=[ReadOrganizationUserModal.model_validate(organization_user).model_dump() for organization_user in
                  organization_users],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )
