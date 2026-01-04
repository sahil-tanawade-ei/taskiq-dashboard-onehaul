from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppNotFoundError, AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.commands.create_organization_user_persona_tags import CreateOrganizationUserPersonaTags
from app.services.organization.repositories.organization_user_repository import (
    OrganizationUserRepository,
)
from app.services.organization.schemas.organization_user import OrganizationUserRead
from app.services.organization.schemas.update_organization_user import (
    UpdateOrganizationUserRequest,
    UpdateOrganizationUserResponse,
)
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.schemas.user_schema import UserReadSummary, UserUpdate


class UpdateOrganizationUser(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateOrganizationUserRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=True)
        self.request_dto = request_dto
        self.organization_user_repo = OrganizationUserRepository(db_session=db_session)
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self) -> UpdateOrganizationUserResponse:
        organization_user = await self.organization_user_repo.find_by_id(self.request_dto.organization_user_id)
        if not organization_user:
            raise AppNotFoundError(f"Organization user with ID {self.request_dto.organization_user_id} not found")

        user_update_data = {}
        if self.request_dto.name is not None:
            user_update_data["name"] = self.request_dto.name
        if self.request_dto.alternate_email is not None:
            user_update_data["alternate_email"] = self.request_dto.alternate_email
        if self.request_dto.primary_mobile_number is not None:
            user_update_data["primary_mobile_number"] = self.request_dto.primary_mobile_number
        if self.request_dto.primary_mobile_country_code is not None:
            user_update_data["primary_mobile_country_code"] = self.request_dto.primary_mobile_country_code
        if self.request_dto.alternate_mobile_number is not None:
            user_update_data["alternate_mobile_number"] = self.request_dto.alternate_mobile_number
        if self.request_dto.alternate_mobile_country_code is not None:
            user_update_data["alternate_mobile_country_code"] = self.request_dto.alternate_mobile_country_code

        if user_update_data:
            user = await self.user_repo.find_by_id(organization_user.user_id)
            if not user:
                raise AppNotFoundError(f"User with ID {organization_user.user_id} not found")

            user_update_dto = UserUpdate(id=user.id, **user_update_data)
            await self.user_repo.update_user(user, user_update_dto)

        organization_user_update_data = {}
        if self.request_dto.work_scope is not None:
            organization_user_update_data["work_scope"] = self.request_dto.work_scope
        if self.request_dto.tags is not None:
            organization_user_update_data["tags"] = self.request_dto.tags

        if organization_user_update_data:
            organization_user = await self.organization_user_repo.update_organization_user(organization_user, **organization_user_update_data)

            if self.request_dto.tags:
                await self._update_organization_user_persona_tags(organization_user)

        response_data = {
            "id": organization_user.id,
            "organization_id": organization_user.organization_id,
            "organization_persona_id": organization_user.organization_persona_id,
            "user_id": organization_user.user_id,
            "state": organization_user.state,
        }

        return UpdateOrganizationUserResponse.model_validate(response_data)

    async def _update_organization_user_persona_tags(self, organization_user):
        """Update organization user persona tags."""
        if not self.request_dto.tags:
            return

        create_tags_command = CreateOrganizationUserPersonaTags(
            organization_persona_id=organization_user.organization_persona_id,
            tags=self.request_dto.tags,
            db_session=self.db_session,
        )

        await create_tags_command.execute()

