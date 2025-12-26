from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.repositories.search_document_repository import (
    SearchDocumentRepository,
)
from app.services.searches.schemas.create_search_document_command import (
    CreateSearchDocumentCommandRequest,
    CreateSearchDocumentCommandResponse,
)
from app.services.searches.schemas.search_document import SearchDocumentCreate


class CreateSearchDocument(AsyncBaseCommand):
    def __init__(
            self, request_dto: CreateSearchDocumentCommandRequest,
            db_session: AsyncSession,
    ):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.document_repo = SearchDocumentRepository(db_session=db_session)

    async def execute(self) -> CreateSearchDocumentCommandResponse:
        dto = SearchDocumentCreate(**self.request_dto.to_dict())
        document = await self.document_repo.create_search_document(dto=dto)
        return CreateSearchDocumentCommandResponse.model_validate(document)
