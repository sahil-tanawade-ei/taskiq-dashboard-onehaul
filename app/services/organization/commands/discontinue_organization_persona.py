from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.organization_enums import OrganizationPersonaState
from app.core.error_handler import AppDatabaseError, AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.schemas.discontinue_organization_persona import (
    DiscontinueOrganizationPersonaRequestDto,
    DiscontinueOrganizationPersonaResponseDto,
)


class DiscontinueOrganizationPersona(AsyncBaseCommand):
    def __init__(self, request_dto: DiscontinueOrganizationPersonaRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=True)
        self.request_dto = request_dto

    async def execute(self) -> DiscontinueOrganizationPersonaResponseDto:
        # Fetch the organization persona
        query = select(OrganizationPersona).where(
            OrganizationPersona.id == self.request_dto.organization_persona_id
        )
        result = await self.db_session.execute(query)
        persona = result.scalar_one_or_none()

        if not persona:
            raise AppNotFoundError(
                f"Organization persona with id {self.request_dto.organization_persona_id} not found"
            )

        # Update state to blocked
        try:
            persona.state = OrganizationPersonaState.BLOCKED.value
            await self.db_session.flush()
        except Exception as e:
            raise AppDatabaseError(
                message="Failed to discontinue organization persona",
                details={"error": str(e)}
            )

        return DiscontinueOrganizationPersonaResponseDto.model_validate({
            "id": persona.id,
            "organization_persona_id": persona.id,
            "state": persona.state,
            "message": "Organization persona discontinued successfully",
        })

