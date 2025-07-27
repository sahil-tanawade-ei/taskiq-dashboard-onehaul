from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.commands.create_organization_persona import CreateOrganizationPersona
from app.services.organization.schemas.create_organization import CreateOrganizationRequestDto, \
    CreateOrganizationResponseDto
from app.services.organization.repositories.organization_repository import OrganizationRepository
from app.services.organization.schemas.create_organization_persona import CreateOrganizationPersonaRequestDto
from app.services.organization.schemas.organization import OrganizationCreate


class CreateOrganization(AsyncBaseCommand):
    def __init__(self, request_dto: CreateOrganizationRequestDto, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.organization_repo = OrganizationRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationResponseDto:
        organization = await self._create_organization()

        await self._create_organization_persona(organization)

        return CreateOrganizationResponseDto.model_validate(organization)

    async def _create_organization(self):
        organization_create_dto = OrganizationCreate.model_validate(self.request_dto.to_dict())
        return await self.organization_repo.create_organization(dto=organization_create_dto)

    async def _create_organization_persona(self, organization):
        for persona in self.request_dto.personas:
            create_persona_dto = CreateOrganizationPersonaRequestDto(
                organization_id=organization.id, persona_type=persona
            )

            command = CreateOrganizationPersona(request_dto=create_persona_dto, db_session=self.db_session)
            await command.run()
