from sqlalchemy.exc import SQLAlchemyError

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.schemas.organization_persona import (
    OrganizationPersonaCreate,
    OrganizationPersonaRead,
)


class OrganizationPersonaRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model='Organization')

    async def create_organization_persona(self, dto: OrganizationPersonaCreate) -> OrganizationPersonaRead:
        try:
            organization_persona = OrganizationPersona(**dto.to_dict())
            organization_persona = await self.add_and_flush(organization_persona)
            return OrganizationPersonaRead.model_validate(organization_persona)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create organization persona", details={"error": str(e)})
