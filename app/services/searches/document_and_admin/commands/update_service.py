from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.document_and_admin.repositories.search_document_and_admin_repository import (
    SearchDocumentAndAdminServiceRepository,
)
from app.services.searches.document_and_admin.schemas.update_search_document_and_admin_schema import (
    UpdateSearchDocumentAndAdminServiceRequest,
    UpdateSearchDocumentAndAdminServiceResponse,
)


class UpdateSearchDocumentAndAdminService(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateSearchDocumentAndAdminServiceRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchDocumentAndAdminServiceRepository(db_session=db_session)

    async def execute(self) -> UpdateSearchDocumentAndAdminServiceResponse:
        update_payload = (
            self.request_dto.model_dump()
            if hasattr(self.request_dto, "model_dump")
            else self.request_dto.dict()
        )

        update_dto = UpdateSearchDocumentAndAdminServiceRequest.model_validate(update_payload)

        service = await self.repo.update_service(update_dto.id, update_dto)

        return UpdateSearchDocumentAndAdminServiceResponse.model_validate(service)

