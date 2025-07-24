from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.organization.schemas.create_organization import CreateOrganizationRequestDto, CreateOrganizationResponseDto
from app.services.organization.repositories.create_organization_repository import CreateOrganizationRepository
from app.services.organization.schemas.organization import CreateOrganizationModal, ReadOrganizationModal
from app.services.organization.commands.create_organization_persona import CreateOrganizationPersona
from app.services.organization.schemas.create_organization_persona import  CreateOrganizationPersonaRequestDto
class CreateOrganization(BaseCommand):
    def __init__(self, request_dto: CreateOrganizationRequestDto,
                 db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.organization_repository = CreateOrganizationRepository(db_session = db_session)

    async def execute(self) -> CreateOrganizationResponseDto:

        create_organization_dto = CreateOrganizationModal.model_validate(
            self.request_dto.model_dump(exclude_none=True)
        )

        create_organization = await self.organization_repository.create_organization(
            create_organization_dto = create_organization_dto
        )

        if self.request_dto.persona:
            await self.create_personas(create_organization)

        return CreateOrganizationResponseDto.model_validate(create_organization)


    async def create_personas(self, create_organization):
            [
                await CreateOrganizationPersona(
                    request_dto = CreateOrganizationPersonaRequestDto(
                        organization_id=create_organization.id,
                        persona_type=persona
                    ), db_session = self.db_session
                ).execute()
                for persona in self.request_dto.persona
            ]