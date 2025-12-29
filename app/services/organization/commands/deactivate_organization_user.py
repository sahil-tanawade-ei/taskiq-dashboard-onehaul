from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.repositories.organization_user_repository import (
    OrganizationUserRepository,
)
from app.services.organization.schemas.deactivate_organization_user import (
    DeactivateOrganizationUserRequest,
    DeactivateOrganizationUserResponse,
)


class DeactivateOrganizationUser(AsyncBaseCommand):
    def __init__(self, request_dto: DeactivateOrganizationUserRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=True)
        self.request_dto = request_dto
        self.organization_user_repo = OrganizationUserRepository(db_session=db_session)

    async def execute(self) -> DeactivateOrganizationUserResponse:
        organization_user = await self.organization_user_repo.find_by_id(self.request_dto.organization_user_id)
        if not organization_user:
            raise AppNotFoundError(f"Organization user with ID {self.request_dto.organization_user_id} not found")

        await self.organization_user_repo.mark_as_inactive(organization_user)

        response_data = {
            "id": organization_user.id,
            "organization_id": organization_user.organization_id,
            "organization_persona_id": organization_user.organization_persona_id,
            "user_id": organization_user.user_id,
            "state": organization_user.state,
        }

        return DeactivateOrganizationUserResponse.model_validate(response_data)

