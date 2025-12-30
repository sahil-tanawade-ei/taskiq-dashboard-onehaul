from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.document_and_admin.models.search_document_and_admin_service import (
    SearchDocumentAndAdminService,
)
from app.services.searches.document_and_admin.schemas.search_document_and_admin_schema import (
    SearchDocumentAndAdminServiceCreate,
    SearchDocumentAndAdminServiceRead,
    SearchDocumentAndAdminServiceUpdate,
)


class SearchDocumentAndAdminServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SearchDocumentAndAdminService)
        self.db_session = db_session

    async def create_service(self, payload: SearchDocumentAndAdminServiceCreate) -> SearchDocumentAndAdminServiceRead:
        """Create a new SearchDocumentAndAdminService from the provided payload.

        Returns the created model instance. Raises AppDatabaseError on DB errors.
        """
        try:
            svc = SearchDocumentAndAdminService(**payload.to_dict())

            await self.add_and_flush(svc)
            return SearchDocumentAndAdminServiceRead.model_validate(svc)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating documentation/admin service: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during documentation/admin service creation: {e!s}") from e

    async def update_service(self, payload: SearchDocumentAndAdminServiceUpdate) -> SearchDocumentAndAdminServiceRead:
        try:
            service = await self.find_by_id(payload.id)
            if service is None:
                raise AppDatabaseError(f"SearchDocumentAndAdminService with id {payload.id} not found")

            update_data = payload.model_dump() if hasattr(payload, 'model_dump') else payload.dict()
            update_data.pop('id', None)

            for key, value in update_data.items():
                if value is not None and hasattr(service, key):
                    setattr(service, key, value)

            await self.update_and_flush(service)
            return SearchDocumentAndAdminServiceRead.model_validate(service)

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while updating documentation/admin service: {e!s}") from e
        except AppDatabaseError:
            raise
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during documentation/admin service update: {e!s}") from e
