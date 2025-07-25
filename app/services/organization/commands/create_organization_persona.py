from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.organization.schemas.organization_persona import ReadOrganizationPersonaModal, \
    CreateOrganizationPersonaModal
from app.services.organization.repositories.create_organization_persona_repository import \
    CreateOrganizationPersonaRepository
from app.services.organization.schemas.create_organization_persona import CreateOrganizationPersonaResponseDto, \
    CreateOrganizationPersonaRequestDto


class CreateOrganizationPersona(BaseCommand):
    def __init__(self, request_dto: CreateOrganizationPersonaRequestDto,
                 db_session: AsyncSession):
        self.request_dto = request_dto
        self.organization_repository = CreateOrganizationPersonaRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationPersonaResponseDto:
        create_organization_dto = CreateOrganizationPersonaModal.model_validate(
            self.request_dto.model_dump(exclude_none=True)
        )

        tenant_currency = await self.organization_repository.create_organization_persona(
            create_organization_persona_dto=create_organization_dto
        )

        return CreateOrganizationPersonaResponseDto.model_validate(tenant_currency)
