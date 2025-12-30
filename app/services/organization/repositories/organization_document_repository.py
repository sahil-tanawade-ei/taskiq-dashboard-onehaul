from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select

from app.constants.enums.organization_enums import OrganizationPersonaState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_document import OrganizationDocument
from app.services.organization.schemas.create_organization_document import (
    OrganizationDocumentCreate,
    OrganizationDocumentRead,
)


class OrganizationDocumentRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=OrganizationDocument)

    async def create_organization_document(self, dto: OrganizationDocumentCreate) -> OrganizationDocumentRead:
        try:
            organization_document = OrganizationDocument(**dto.to_dict())
            organization_document = await self.add_and_flush(organization_document)
            return OrganizationDocumentRead.model_validate(organization_document.to_dict())
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create organization document", details={"error": str(e)})

    async def mark_sez_documents_as_inactive(self, source_id: int, source_type: str) -> None:
        """Mark all active SEZ documents for a given source as inactive."""
        try:
            query = select(OrganizationDocument).where(
                OrganizationDocument.source_id == source_id,
                OrganizationDocument.source_type == source_type,
                OrganizationDocument.state == OrganizationPersonaState.ACTIVE.value
            )
            result = await self.db_session.execute(query)
            documents = result.scalars().all()
            
            for document in documents:
                document.state = OrganizationPersonaState.INACTIVE.value
                await self.update_and_flush(document)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to mark SEZ documents as inactive", details={"error": str(e)})
