from sqlalchemy.exc import SQLAlchemyError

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