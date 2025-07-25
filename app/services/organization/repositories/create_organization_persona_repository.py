from app.extensions.base_repository import BaseRepository
from app.services.organization.schemas.organization_persona import OrganizationPersonaRead, \
    OrganizationPersonaCreate
from app.services.organization.models.organization_persona import OrganizationPersona


class CreateOrganizationPersonaRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model='Organization')

    async def create_organization_persona(
            self, create_organization_persona_dto: OrganizationPersonaCreate
    ) -> OrganizationPersonaRead:
        try:
            payload = create_organization_persona_dto.model_dump(exclude_none=True)

            payload = OrganizationPersona(**payload)

            self.db_session.add(payload)
            await self.db_session.flush()
            return payload
        except Exception as e:
            raise e
