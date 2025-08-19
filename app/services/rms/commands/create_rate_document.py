from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.repositories.rate_document_repository import RateDocumentRepository
from app.services.rms.schemas.create_rate_document import (
    CreateRateDocumentRequest,
    CreateRateDocumentResponse,
)
from app.services.rms.schemas.rate_document import RateDocumentCreate


class CreatRateDocument(AsyncBaseCommand):
    def __init__(self, request_dto: CreateRateDocumentRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_document_repo = RateDocumentRepository(db_session=db_session)
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)

    async def execute(self) -> CreateRateDocumentResponse:
        rate_detail = self.rate_detail_repo.find_by_id(self.request_dto.rate_detail_id)

        if not rate_detail:
            raise AppValidationError(details={"rate_detail_id": "Rate detail not found."})

        create_dto = RateDocumentCreate.model_validate(self.request_dto)

        rate_document = await self.rate_document_repo.create_rate_document(dto=create_dto)

        return CreateRateDocumentResponse.model_validate(rate_document)
