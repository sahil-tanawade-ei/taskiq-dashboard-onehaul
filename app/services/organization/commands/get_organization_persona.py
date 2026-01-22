from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.organization_enums import OrganizationPersonaState
from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization import Organization
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.get_organization_persona import (
    GetOrganizationPersonaRequestDto,
    GetOrganizationPersonaResponseDto,
)


class GetOrganizationPersona(AsyncBaseCommand):
    def __init__(self, request_dto: GetOrganizationPersonaRequestDto, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.tenant_entity_id = request_dto.tenant_entity_id
        self.organization_persona_id = request_dto.organization_persona_id
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)

    async def execute(self) -> GetOrganizationPersonaResponseDto:
        query = select(OrganizationPersona).where(
            OrganizationPersona.id == self.organization_persona_id,
            OrganizationPersona.tenant_entity_id == self.tenant_entity_id
        ).options(
            selectinload(OrganizationPersona.organization).selectinload(Organization.country),
            selectinload(OrganizationPersona.tenant_entity),
        )

        result = await self.db_session.execute(query)
        op = result.scalar_one_or_none()

        if not op:
            raise AppNotFoundError(f"Organization persona with id {self.organization_persona_id} not found")

        persona_data = {
            "id": op.id,
            "organization_id": op.organization_id,
            "persona_type": op.persona_type,
            "blocked_reason": op.blocked_reason,
            "business_name": op.business_name,
            "business_type": op.business_type,
            "state": op.state,
            "display_id": op.display_id,
            "created_at": op.created_at,
            "updated_at": op.updated_at,
        }

        if op.organization:
            persona_data["organization"] = {
                "id": op.organization.id,
                "legal_name": op.organization.legal_name,
                "trade_name": op.organization.trade_name,
                "tax_number": op.organization.tax_number,
                "country_details": None,
            }
            if op.organization.country:
                persona_data["organization"]["country_details"] = {
                    "id": op.organization.country.id,
                    "name": op.organization.country.name,
                    "code": op.organization.country.country_code,
                }

        if op.tenant_entity:
            persona_data["tenant_entity"] = {
                "id": op.tenant_entity.id,
                "legal_name": op.tenant_entity.legal_name,
                "short_name": op.tenant_entity.short_name,
            }

        return GetOrganizationPersonaResponseDto.model_validate(persona_data)

