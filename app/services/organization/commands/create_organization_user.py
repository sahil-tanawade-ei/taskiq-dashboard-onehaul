from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.repositories.organization_user_repository import (
    OrganizationUserRepository,
)
from app.services.organization.schemas.create_organization_user import (
    CreateOrganizationUserRequest,
    CreateOrganizationUserResponse,
)
from app.services.organization.schemas.organization_user import OrganizationUserCreate
from app.services.organization.models.organization_user import OrganizationUser
from app.core.error_handler import AppValidationError, AppNotFoundError
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.users.models.user import User


class CreateOrganizationUser(AsyncBaseCommand):
    def __init__(self, request_dto: CreateOrganizationUserRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.organization_user_repo = OrganizationUserRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationUserResponse:
        organization_user_create_dto = OrganizationUserCreate.model_validate(self.request_dto)

        organization_user = await self.organization_user_repo.create_organization_user(
            dto=organization_user_create_dto
        )

        return CreateOrganizationUserResponse.model_validate(organization_user)
