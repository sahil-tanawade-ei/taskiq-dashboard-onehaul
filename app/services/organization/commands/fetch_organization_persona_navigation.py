from sqlalchemy import asc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.organization_enums import OrganizationPersonaState
from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.fetch_organization_persona_navigation import (
    FetchOrganizationPersonaNavigationRequestDto,
    FetchOrganizationPersonaNavigationResponseDto,
)
from app.services.organization.schemas.list_organization_personas import (
    DirectFilterFields,
    IndirectFilterFields,
)


class FetchOrganizationPersonaNavigation(AsyncBaseCommand):
    def __init__(
        self,
        request_dto: FetchOrganizationPersonaNavigationRequestDto,
        db_session: AsyncSession,
        tenant_entity_id: int,
    ):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.tenant_entity_id = tenant_entity_id
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)

    async def execute(self) -> FetchOrganizationPersonaNavigationResponseDto:
        current_persona = await self.organization_persona_repo.find_persona_by_id_and_tenant(
            organization_persona_id=self.request_dto.organization_persona_id,
            tenant_entity_id=self.tenant_entity_id
        )
        if not current_persona:
            raise AppNotFoundError(
                f"Organization persona with id {self.request_dto.organization_persona_id} not found"
            )

        query = select(OrganizationPersona.id).where(
            OrganizationPersona.tenant_entity_id == self.tenant_entity_id,
            OrganizationPersona.state == self.request_dto.state
        )

        filters = self.request_dto.filters or {}
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        if filters:
            query = self.organization_persona_repo.apply_direct_filter(
                query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
            )
            query = self.organization_persona_repo.apply_indirect_filter(
                query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
            )

        query = self.organization_persona_repo.apply_sorting(query, sort_by, sort_order)

        result = await self.db_session.execute(query)
        persona_ids = [row[0] for row in result.all()]
        total_count = len(persona_ids)

        if not persona_ids:
            return FetchOrganizationPersonaNavigationResponseDto(
                next_id=None,
                prev_id=None,
                index=0,
                size=total_count
            )

        # Find the current persona's index
        try:
            current_index = persona_ids.index(self.request_dto.organization_persona_id)
        except ValueError:
            return FetchOrganizationPersonaNavigationResponseDto(
                next_id=None,
                prev_id=None,
                index=0,
                size=total_count
            )

        # Get next and previous IDs
        next_id = persona_ids[current_index + 1] if current_index + 1 < len(persona_ids) else None
        prev_id = persona_ids[current_index - 1] if current_index > 0 else None

        return FetchOrganizationPersonaNavigationResponseDto(
            next_id=next_id,
            prev_id=prev_id,
            index=current_index + 1,
            size=total_count
        )

