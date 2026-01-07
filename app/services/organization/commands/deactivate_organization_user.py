from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.organization_enums import OrganizationStakeholderState
from app.core.error_handler import AppBusinessLogicError, AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_stakeholder import OrganizationStakeholder
from app.services.organization.repositories.organization_stakeholder_repository import (
    OrganizationStakeholderRepository,
)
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
        self.organization_stakeholder_repo = OrganizationStakeholderRepository(db_session=db_session)

    async def execute(self) -> DeactivateOrganizationUserResponse:
        organization_user = await self.organization_user_repo.find_by_id(self.request_dto.organization_user_id)
        if not organization_user:
            raise AppNotFoundError(f"Organization user with ID {self.request_dto.organization_user_id} not found")

        organization_users_count = await self.organization_user_repo.get_organization_users_count(organization_user.organization_persona_id)
        if organization_users_count == 1:
            raise AppBusinessLogicError("Cannot deactivate the last organization user")

        await self.organization_user_repo.mark_as_inactive(organization_user)

        await self._deactivate_organization_stakeholder(organization_user.id)

        response_data = {
            "id": organization_user.id,
            "organization_id": organization_user.organization_id,
            "organization_persona_id": organization_user.organization_persona_id,
            "user_id": organization_user.user_id,
            "state": organization_user.state,
        }

        return DeactivateOrganizationUserResponse.model_validate(response_data)

    async def _deactivate_organization_stakeholder(self, organization_user_id: int):
        query = select(OrganizationStakeholder).where(
            OrganizationStakeholder.organization_user_id == organization_user_id,
            OrganizationStakeholder.state == OrganizationStakeholderState.ACTIVE.value
        )
        result = await self.db_session.execute(query)
        stakeholder = result.scalar_one_or_none()

        if stakeholder:
            await self.organization_stakeholder_repo.mark_as_inactive(stakeholder)

