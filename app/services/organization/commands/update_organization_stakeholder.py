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
from app.services.tenant.commands.get_tenant_user_reporting_manager_ids import GetTenantUserReportingManagerIds
from app.services.tenant.schemas.get_tenant_user_reporting_manager_ids import GetTenantUserReportingManagerIdsRequest
from app.constants.enums.oh_admin_enums import ResourceFunction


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
        
        if organization_stakeholder.stakeholder_id != self.request_dto.stakeholder_id:
            reporting_manager_ids = await self._get_reporting_manager_ids()
            if reporting_manager_ids:
                stakeholder_update_data["stakeholder_rm_ids"] = reporting_manager_ids
            else:
                stakeholder_update_data["stakeholder_rm_ids"] = []

        if stakeholder_update_data:
            organization_stakeholder = await self.stakeholder_repo.update_stakeholder(organization_stakeholder, **stakeholder_update_data)

        response_data = {
            "id": organization_stakeholder.id,
            "state": organization_stakeholder.state,
        }

        return UpdateOrganizationStakeholderResponse.model_validate(response_data)

    async def _get_reporting_manager_ids(self) -> list[int]:
        get_reporting_manager_ids_dto = GetTenantUserReportingManagerIdsRequest(
            user_id=self.request_dto.stakeholder_id,
            functional_mapping_id=self.request_dto.functional_mapping_id,
            role_function=ResourceFunction.SALES.value
        )
        get_reporting_manager_ids_command = GetTenantUserReportingManagerIds(request_dto=get_reporting_manager_ids_dto, db_session=self.db_session)
        reporting_manager_ids = await get_reporting_manager_ids_command.execute()
        return reporting_manager_ids
