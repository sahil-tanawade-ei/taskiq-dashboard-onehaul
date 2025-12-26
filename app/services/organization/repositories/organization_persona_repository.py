from app.services.organization.schemas.update_organization_persona import UpdateOrganizationPersonaRequestDto
from sqlalchemy.future import select
from sqlalchemy.exc import SQLAlchemyError

import random

from app.constants.enums.organization_enums import OrganizationPersonaType
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.schemas.organization_persona import (
    OrganizationPersonaRead,
)
from app.services.organization.schemas.create_organization_persona import OrganizationPersonaCreate
from sqlalchemy.sql.selectable import Select
from sqlalchemy import or_

class OrganizationPersonaRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=OrganizationPersona)

    async def create_organization_persona(self, dto: OrganizationPersonaCreate) -> OrganizationPersonaRead:
        try:
            organization_persona = OrganizationPersona(**dto.to_dict())
            organization_persona = await self.add_and_flush(organization_persona)
            return OrganizationPersonaRead.model_validate(organization_persona)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create organization persona", details={"error": str(e)})

    async def update_organization_persona(self, update_dto: UpdateOrganizationPersonaRequestDto) -> OrganizationPersonaRead:
        try:
            persona = await self.find_by_id(update_dto.id)
            if not persona:
                raise AppDatabaseError(message=f"Organization persona with id {update_dto.id} not found", details={})
            for key, value in update_dto.to_dict(exclude_unset=True, exclude={"id"}).items():
                setattr(persona, key, value)
            await self.db_session.flush()
            return OrganizationPersonaRead.model_validate(persona)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to update organization persona", details={"error": str(e)})

    async def generate_display_id(self, persona_type: OrganizationPersonaType) -> str:
        persona_prefix = "B" if persona_type == OrganizationPersonaType.BUYER else "S"
        random_number = random.randint(1000, 9999)
        display_id = f"ORG_{persona_prefix}_{random_number}"
        query = select(OrganizationPersona).where(OrganizationPersona.display_id == display_id)
        result = await self.db_session.execute(query)
        persona = result.scalar_one_or_none()
        if persona:
            return await self.generate_display_id(persona_type)
        return display_id

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        search_term = f"%{search_query}%"
        query = query.join(OrganizationPersona.organization)
        query = query.where(
            or_(
                OrganizationPersona.business_name.ilike(search_term),
            )
        )
        return query
