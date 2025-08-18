from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_document import CreatRateDocument
from app.services.rms.models.rate_detail import RateDetail
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.repositories.rate_document_repository import RateDocumentRepository
from app.services.rms.schemas.create_rate_document import CreateRateDocumentRequest
from app.services.rms.schemas.update_rate_detail import (
    UpdateRateDetailRequest,
    UpdateRateDetailResponse,
)


class UpdateRateDetail(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateRateDetailRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)
        self.rate_document_repo = RateDocumentRepository(db_session=db_session)

    async def execute(self) -> UpdateRateDetailResponse:
        rate_detail = await self.rate_detail_repo.find_by_id(self.request_dto.id)

        if not rate_detail:
            raise AppValidationError(details={"id": "Rate detail not found"})

        rate_detail = await self.rate_detail_repo.update_rate_detail(self.request_dto, rate_detail)

        await self._update_rate_proofs(rate_detail.id)

        return UpdateRateDetailResponse.model_validate(rate_detail)

    async def _update_rate_proofs(self, rate_detail_id: int):
        if not self.request_dto.rate_proofs:
            return

        await self.rate_document_repo.remove_existing_document(rate_detail_id=rate_detail_id)

        await self._create_rate_document(rate_detail_id)

    async def _create_rate_document(self, rate_detail_id: int):
        if not self.request_dto.rate_proofs:
            return

        for proof in self.request_dto.rate_proofs:
            create_document_request = CreateRateDocumentRequest.model_validate(
                {**proof.to_dict(), "rate_detail_id": rate_detail_id}
            )
            await CreatRateDocument(request_dto=create_document_request, db_session=self.db_session).run()
