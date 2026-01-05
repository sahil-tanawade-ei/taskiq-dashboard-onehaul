from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select as future_select
from sqlalchemy.orm import selectinload

from app.core.error_handler import AppNotFoundError, AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.repositories.organization_user_repository import (
    OrganizationUserRepository,
)
from app.services.organization.schemas.list_organization_users import (
    DirectFilterFields,
    IndirectFilterFields,
    ListOrganizationUsersRequestDto,
    ListOrganizationUsersResponseDto,
)
from app.services.organization.schemas.organization_user import (
    OrganizationUserWithUserRead,
)


class ListOrganizationUsers(AsyncBaseCommand):
    def __init__(self, request_dto: ListOrganizationUsersRequestDto, db_session: AsyncSession, tenant_entity_id: int):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.db_session = db_session
        self.organization_user_repo = OrganizationUserRepository(self.db_session)
        self.tenant_entity_id = tenant_entity_id
    async def execute(self) -> ListOrganizationUsersResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order
        organization_persona_id = self.request_dto.organization_persona_id

        persona_query = select(OrganizationPersona).where(
            OrganizationPersona.id == organization_persona_id,
            OrganizationPersona.tenant_entity_id == self.tenant_entity_id
        )
        persona_result = await self.db_session.execute(persona_query)
        persona = persona_result.scalar_one_or_none()

        if not persona:
            raise AppNotFoundError(f"Organization persona with id {organization_persona_id} not found")

        query = select(OrganizationUser).where(
            OrganizationUser.organization_persona_id == persona.id
        ).options(selectinload(OrganizationUser.user))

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
                OrganizationUserWithUserRead.model_validate(organization_user)
                for organization_user in organization_users
            ],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )
