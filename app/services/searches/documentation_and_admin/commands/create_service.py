from collections.abc import Mapping

from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.documentation_and_admin.repositories.search_documentation_and_admin_repository import (
    SearchDocumentationAndAdminChargesServiceRepository,
)
from app.services.searches.documentation_and_admin.schemas.create_search_documentation_and_admin_schema import (
    CreateSearchDocumentationAndAdminChargesServiceRequest,
    CreateSearchDocumentationAndAdminChargesServiceResponse,
)


class CreateSearchDocumentationAndAdminChargesService(AsyncBaseCommand):
    """Command to create a SearchDocumentationAndAdminChargesService."""

    def __init__(self, request_dto: CreateSearchDocumentationAndAdminChargesServiceRequest | Mapping, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchDocumentationAndAdminChargesServiceRepository(db_session=db_session)

    async def execute(self) -> CreateSearchDocumentationAndAdminChargesServiceResponse:
        if isinstance(self.request_dto, CreateSearchDocumentationAndAdminChargesServiceRequest):
            create_dto = self.request_dto
        else:
            create_dto = CreateSearchDocumentationAndAdminChargesServiceRequest(**self.request_dto)

        svc = await self.repo.create_service(create_dto)

        return CreateSearchDocumentationAndAdminChargesServiceResponse.model_validate(svc)

