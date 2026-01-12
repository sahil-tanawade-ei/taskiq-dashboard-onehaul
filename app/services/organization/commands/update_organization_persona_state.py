from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppBusinessLogicError, AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.update_organization_persona_status import (
    UpdateOrganizationPersonaStateRequestDto,
    UpdateOrganizationPersonaStateResponseDto,
)


class UpdateOrganizationPersonaState(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateOrganizationPersonaStateRequestDto, db_session: AsyncSession, tenant_entity_id: int):
        super().__init__(db_session=db_session, with_transaction=True)
        self.request_dto = request_dto
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)
        self.tenant_entity_id = tenant_entity_id
    async def execute(self) -> UpdateOrganizationPersonaStateResponseDto:
        persona = await self.organization_persona_repo.find_persona_by_id_and_tenant(self.request_dto.organization_persona_id, self.tenant_entity_id)
        if not persona:
            raise AppNotFoundError(f"Organization persona with id {self.request_dto.organization_persona_id} not found")

        if persona.state == self.request_dto.state:
            raise AppBusinessLogicError(f"Organization persona with id {self.request_dto.organization_persona_id} is already in {self.request_dto.state} state")

        organization_persona = await self.organization_persona_repo.update_state(
            persona,
            self.request_dto.state,
            self.request_dto.blocked_reason
        )

        return UpdateOrganizationPersonaStateResponseDto.model_validate({
            "id": organization_persona.id,
            "state": organization_persona.state,
            "message": "Organization persona state updated successfully",
        })

