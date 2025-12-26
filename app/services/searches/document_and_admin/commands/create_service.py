from collections.abc import Mapping

from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.document_and_admin.repositories.search_document_and_admin_repository import (
    SearchDocumentAndAdminServiceRepository,
)
from app.services.searches.document_and_admin.schemas.create_search_document_and_admin_schema import (
    CreateSearchDocumentAndAdminServiceRequest,
    CreateSearchDocumentAndAdminServiceResponse,
)


class CreateSearchDocumentAndAdminService(AsyncBaseCommand):
    """Command to create a SearchDocumentAndAdminService."""

    def __init__(self, request_dto: CreateSearchDocumentAndAdminServiceRequest | Mapping, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchDocumentAndAdminServiceRepository(db_session=db_session)

    async def execute(self) -> CreateSearchDocumentAndAdminServiceResponse:
        if isinstance(self.request_dto, CreateSearchDocumentAndAdminServiceRequest):
            create_dto = self.request_dto
        else:
            create_dto = CreateSearchDocumentAndAdminServiceRequest(**self.request_dto)

        svc = await self.repo.create_service(create_dto)

        return CreateSearchDocumentAndAdminServiceResponse.model_validate(svc)

