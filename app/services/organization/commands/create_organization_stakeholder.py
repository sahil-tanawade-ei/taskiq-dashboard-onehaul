from sqlalchemy.ext.asyncio import AsyncSession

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

class CreateOrganizationStakeholder(AsyncBaseCommand):
    def __init__(self, request_dto: CreateOrganizationStakeholderRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.stakeholder_repo = OrganizationStakeholderRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationStakeholderResponseDto:
        create_organization_stakeholder = await self._create_organization_stakeholder()
        return CreateOrganizationStakeholderResponseDto.model_validate(create_organization_stakeholder)

    async def _create_organization_stakeholder(self) -> OrganizationStakeholderRead:
        stakeholder_data = self.request_dto.to_dict()
        organization_stakeholder = OrganizationStakeholderCreate.model_validate(stakeholder_data)
        create_organization_stakeholder = await self.stakeholder_repo.create_stakeholder(dto=organization_stakeholder)
        return create_organization_stakeholder

