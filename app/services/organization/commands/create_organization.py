from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.organization.schemas.create_organization import CreateOrganizationRequestDto, CreateOrganizationResponseDto
from app.services.organization.repositories.create_organization_repository import CreateOrganizationRepository
from app.services.organization.schemas.organization import CreateOrganizationModal, ReadOrganizationModal

class CreateOrganization(BaseCommand):
    def __init__(self, request_dto: CreateOrganizationRequestDto,
                 db_session: AsyncSession):
        self.request_dto = request_dto
        self.organization_repository = CreateOrganizationRepository

    async def execute(self) -> CreateOrganizationResponseDto:
        create_organization_dto = CreateOrganizationModal.model_validate(
            self.request_dto.model_dump(exclude_none=True)
        )

        tenant_currency = await self.organization_repository.create_organization(
            dto=create_organization_dto
        )

        return CreateTenantCurrencyResponse.model_validate(tenant_currency)
