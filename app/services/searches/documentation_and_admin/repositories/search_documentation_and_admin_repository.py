from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.documentation_and_admin.models.search_documentation_and_admin_service import (
    SearchDocumentationAndAdminChargesService,
)
from app.services.searches.documentation_and_admin.schemas.search_documentation_and_admin_schema import (
    SearchDocumentationAndAdminChargesServiceCreate,
    SearchDocumentationAndAdminChargesServiceRead,
)


class SearchDocumentationAndAdminChargesServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SearchDocumentationAndAdminChargesService)
        self.db_session = db_session

    async def create_service(self, payload: SearchDocumentationAndAdminChargesServiceCreate) -> SearchDocumentationAndAdminChargesServiceRead:
        """Create a new SearchDocumentationAndAdminChargesService from the provided payload.

        Returns the created model instance. Raises AppDatabaseError on DB errors.
        """
        try:
            svc = SearchDocumentationAndAdminChargesService(**payload.to_dict())

            await self.add_and_flush(svc)
            return SearchDocumentationAndAdminChargesServiceRead.model_validate(svc)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating documentation/admin service: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during documentation/admin service creation: {e!s}") from e

