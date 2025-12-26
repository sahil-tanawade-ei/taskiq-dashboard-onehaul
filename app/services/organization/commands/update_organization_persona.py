from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.update_organization_persona import (
    UpdateOrganizationPersonaRequestDto,
    UpdateOrganizationPersonaResponseDto,
)
from app.services.organization.schemas.organization_persona import OrganizationPersonaRead


class UpdateOrganizationPersona(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateOrganizationPersonaRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=True)
        self.request_dto = request_dto
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)

    async def execute(self) -> UpdateOrganizationPersonaResponseDto:
        organization_persona = await self.organization_persona_repo.update_organization_persona(self.request_dto)

        return UpdateOrganizationPersonaResponseDto(
            organization_persona=OrganizationPersonaRead.model_validate(organization_persona)
        )

