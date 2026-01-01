from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.repositories.organization_stakeholder_repository import (
    OrganizationStakeholderRepository,
)
from app.services.organization.schemas.update_organization_stakeholder import (
    UpdateOrganizationStakeholderRequest,
    UpdateOrganizationStakeholderResponse,
)


class UpdateOrganizationStakeholder(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateOrganizationStakeholderRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=True)
        self.request_dto = request_dto
        self.stakeholder_repo = OrganizationStakeholderRepository(db_session=db_session)

    async def execute(self) -> UpdateOrganizationStakeholderResponse:
        organization_stakeholder = await self.stakeholder_repo.find_by_id(self.request_dto.organization_stakeholder_id)
        if not organization_stakeholder:
            raise AppNotFoundError(
                f"Organization stakeholder with ID {self.request_dto.organization_stakeholder_id} not found"
            )

        stakeholder_update_data = {}
        stakeholder_update_data = self.request_dto.to_dict()
        stakeholder_update_data.pop("organization_stakeholder_id")
        stakeholder_update_data.pop("stakeholder_id")
        stakeholder_update_data.pop("functional_mapping_id")

        if stakeholder_update_data:
            organization_stakeholder = await self.stakeholder_repo.update_stakeholder(organization_stakeholder, **stakeholder_update_data)

        response_data = {
            "id": organization_stakeholder.id,
            "state": organization_stakeholder.state,
        }

        return UpdateOrganizationStakeholderResponse.model_validate(response_data)

