from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.checkout_document_and_admin_service import (
    CheckoutDocumentAndAdminService,
)
from app.services.checkouts.schemas.checkout_document_and_admin_service import (
    CheckoutDocumentAndAdminServiceCreate,
    CheckoutDocumentAndAdminServiceRead,
)


class CheckoutDocumentAndAdminServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=CheckoutDocumentAndAdminService)

    async def create(self, create_dto: CheckoutDocumentAndAdminServiceCreate) -> CheckoutDocumentAndAdminServiceRead:
        try:
            document_and_admin_service = CheckoutDocumentAndAdminService(**create_dto.to_dict(exclude=['charges']))

            document_and_admin_service = await self.add_and_flush(document_and_admin_service)
            return CheckoutDocumentAndAdminServiceRead.model_validate(document_and_admin_service)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
