from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.organization_user import OrganizationUserRead
from app.services.organization.repositories.organization_user_repository import OrganizationUserRepository
from app.services.organization.schemas.list_organization_users import (
    DirectFilterFields,
    IndirectFilterFields,
    ListOrganizationUsersResponseDto, LisOrganizationUserRead, ListOrganizationUsersRequestDto
)
from app.services.users.schemas.user_schema import UserRead


class ListOrganizationUsers(AsyncBaseCommand):
    def __init__(self, request_dto: ListOrganizationUsersRequestDto, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.db_session = db_session
        self.organization_user_repo = OrganizationUserRepository(self.db_session)

    async def execute(self) -> ListOrganizationUsersResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(OrganizationUser).options(selectinload(OrganizationUser.user))

        query = self.organization_user_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.organization_user_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.organization_user_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.organization_user_repo.apply_sorting(query, sort_by, sort_order)

        organization_users = await self.organization_user_repo.execute_query(query=query)

        return ListOrganizationUsersResponseDto(
            data=[
                LisOrganizationUserRead(
                    **OrganizationUserRead.model_validate(organization_user).to_dict(),
                    user=UserRead.model_validate(organization_user.user)
                )
                for organization_user in organization_users
            ],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )
