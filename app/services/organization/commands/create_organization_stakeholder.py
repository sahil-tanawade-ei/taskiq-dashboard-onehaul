from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.oh_admin_enums import ResourceFunction
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.repositories.organization_stakeholder_repository import (
    OrganizationStakeholderRepository,
)
from app.services.organization.schemas.create_organization_stakeholder import (
    CreateOrganizationStakeholderRequestDto,
    CreateOrganizationStakeholderResponseDto,
    OrganizationStakeholderCreate,
)
from app.services.organization.schemas.organization_stakeholder import OrganizationStakeholderRead
from app.services.tenant.commands.get_tenant_user_reporting_manager_ids import (
    GetTenantUserReportingManagerIds,
)
from app.services.tenant.schemas.get_tenant_user_reporting_manager_ids import (
    GetTenantUserReportingManagerIdsRequest,
)
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.core.error_handler import AppNotFoundError
from app.core.error_handler import AppValidationError

from app.services.organization.commands.validate_organization_stakeholder_uniqueness import (
    ValidateOrganizationStakeholderUniqueness,
)
from app.services.organization.schemas.validate_organization_stakeholder_uniqueness import (
    ValidateOrganizationStakeholderUniquenessRequestDto,
)


class CreateOrganizationStakeholder(AsyncBaseCommand):
    def __init__(self, request_dto: CreateOrganizationStakeholderRequestDto, db_session: AsyncSession, tenant_entity_id: int):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_entity_id = tenant_entity_id
        self.stakeholder_repo = OrganizationStakeholderRepository(db_session=db_session)
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)
    async def execute(self) -> CreateOrganizationStakeholderResponseDto:
        create_organization_stakeholder = await self._create_organization_stakeholder()
        return CreateOrganizationStakeholderResponseDto.model_validate(create_organization_stakeholder)

    async def _create_organization_stakeholder(self) -> OrganizationStakeholderRead:
        organization_persona = await self.organization_persona_repo.find_persona_by_id_and_tenant(self.request_dto.organization_persona_id, self.tenant_entity_id)
        if not organization_persona:
            raise AppNotFoundError(f"Organization persona with id {self.request_dto.organization_persona_id} not found")

        organization_stakeholder_validation = await ValidateOrganizationStakeholderUniqueness(
            request_dto=ValidateOrganizationStakeholderUniquenessRequestDto(
                organization_persona_id=self.request_dto.organization_persona_id,
                stakeholder_type=self.request_dto.stakeholder_type,
                organization_user_id=self.request_dto.organization_user_id,
                service_type=self.request_dto.service_type,
            ),
            db_session=self.db_session,
            tenant_entity_id=self.tenant_entity_id,
        ).execute()
        if not organization_stakeholder_validation.is_valid:
            raise AppValidationError(organization_stakeholder_validation.message)

        stakeholder_data = self.request_dto.to_dict()

        reporting_manager_ids = await self._get_reporting_manager_ids()

        if reporting_manager_ids:
            stakeholder_data["stakeholder_rm_ids"] = reporting_manager_ids
        else:
            stakeholder_data["stakeholder_rm_ids"] = [] # It will be empty for Top level Stakeholders

        organization_stakeholder = OrganizationStakeholderCreate.model_validate(stakeholder_data)
        create_organization_stakeholder = await self.stakeholder_repo.create_stakeholder(dto=organization_stakeholder)
        return create_organization_stakeholder

    async def _get_reporting_manager_ids(self) -> list[int]:
        get_reporting_manager_ids_dto = GetTenantUserReportingManagerIdsRequest(
            user_id=self.request_dto.stakeholder_id,
            functional_mapping_id=self.request_dto.functional_mapping_id,
            role_function=ResourceFunction.SALES.value
        )
        get_reporting_manager_ids_command = GetTenantUserReportingManagerIds(request_dto=get_reporting_manager_ids_dto, db_session=self.db_session)
        response = await get_reporting_manager_ids_command.execute()
        return response.reporting_manager_ids
