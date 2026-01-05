from app.services.organization.schemas.create_organization_poc import OrganizationPocCreate
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.repositories.organization_poc_repository import (
    OrganizationPocRepository,
)
from app.services.organization.repositories.organization_user_repository import (
    OrganizationUserRepository,
)
from app.services.organization.schemas.create_organization_poc import (
    CreateOrganizationPocRequestDto,
    CreateOrganizationPocResponseDto,
)


class CreateOrganizationPoc(AsyncBaseCommand):
    """
    Creates a POC copied from an organization user.
    POC data is stored independently (no FK to users, only optional FK to organization_user).
    """

    def __init__(self, request_dto: CreateOrganizationPocRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.poc_repo = OrganizationPocRepository(db_session=db_session)
        self.organization_user_repo = OrganizationUserRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationPocResponseDto:
        organization_user = await self.organization_user_repo.get_organization_user_by_id(id=self.request_dto.organization_user_id)
        
        if not organization_user:
            raise AppNotFoundError(
                f"User not found for organization user ID {self.request_dto.organization_user_id}."
            )

        organization_poc = OrganizationPocCreate.model_validate(self.request_dto.to_dict())

        create_organization_poc = await self.poc_repo.create_poc(dto=organization_poc)

        return CreateOrganizationPocResponseDto.model_validate(create_organization_poc)
