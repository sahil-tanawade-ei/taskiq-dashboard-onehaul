from app.extensions.base_repository import BaseRepository
from app.services.organization.schemas.create_organization import CreateOrganizationRequestDto, CreateOrganizationResponseDto
from app.services.organization.schemas.organization import CreateOrganizationModal, ReadOrganizationModal
from app.services.organization.models.organization import Organization

class CreateOrganizationRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model='Organization')

    async def create_organization(
            self, create_organization_dto: CreateOrganizationRequestDto
    ) -> ReadOrganizationModal:
        try:
            payload = create_organization_dto.model_dump(exclude_none=True)

            payload = Organization(**payload)

            self.db_session.add(payload)
            await self.db_session.flush()
            return payload
        except Exception as e:
            raise e
