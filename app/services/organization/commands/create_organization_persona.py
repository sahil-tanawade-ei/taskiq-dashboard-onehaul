from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.create_organization_persona import (
    CreateOrganizationPersonaRequestDto,
    CreateOrganizationPersonaResponseDto,
)
from app.services.organization.schemas.create_organization_persona import OrganizationPersonaCreate


class CreateOrganizationPersona(AsyncBaseCommand):
    def __init__(self, request_dto: CreateOrganizationPersonaRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationPersonaResponseDto:
        organization_persona_create_dto = OrganizationPersonaCreate.model_validate(
            self.request_dto.to_dict()
        )

        organization_persona = await self.organization_persona_repo.create_organization_persona(
            dto=organization_persona_create_dto
        )

        return CreateOrganizationPersonaResponseDto.model_validate(organization_persona)
