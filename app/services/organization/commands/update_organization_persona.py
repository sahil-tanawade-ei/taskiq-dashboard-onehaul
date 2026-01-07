from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.organization_persona import OrganizationPersonaRead
from app.services.organization.schemas.update_organization_persona import (
    UpdateOrganizationPersonaRequestDto,
    UpdateOrganizationPersonaResponseDto,
)


class UpdateOrganizationPersona(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateOrganizationPersonaRequestDto, db_session: AsyncSession, tenant_entity_id: int):
        super().__init__(db_session=db_session, with_transaction=True)
        self.request_dto = request_dto
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)
        self.tenant_entity_id = tenant_entity_id
    async def execute(self) -> UpdateOrganizationPersonaResponseDto:
        persona = await self.organization_persona_repo.find_persona_by_id_and_tenant(
            organization_persona_id=self.request_dto.organization_persona_id,
            tenant_entity_id=self.tenant_entity_id
        )
        if not persona:
            raise AppNotFoundError(f"Organization persona with id {self.request_dto.organization_persona_id} not found")

        organization_persona = await self.organization_persona_repo.update_organization_persona(self.request_dto)

        return UpdateOrganizationPersonaResponseDto(
            organization_persona=OrganizationPersonaRead.model_validate(organization_persona)
        )

