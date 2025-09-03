from sqlalchemy.ext.asyncio.session import AsyncSession
from starlette.requests import Request

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_document import CreatRateDocument
from app.services.rms.commands.create_rate_one_assist_detail import CreateRateOneAssistDetail
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.create_rate_detail import (
    CreateRateDetailRequest,
    CreateRateDetailResponse,
)
from app.services.rms.schemas.create_rate_document import CreateRateDocumentRequest
from app.services.rms.schemas.create_rate_one_assist_detail import CreateRateOneAssistDetailRequest
from app.services.rms.schemas.rate_detail import RateDetailCreate


class CreateRateDetail(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: CreateRateDetailRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)
        self.current_user = request.state.current_user
        self.current_tenant_entity_id = request.state.current_tenant_entity_id

    async def execute(self) -> CreateRateDetailResponse:
        create_dto = RateDetailCreate.model_validate(
            {
                **self.request_dto.to_dict(),
                "added_by_user_id": self.current_user['id'],
                "procuring_entity_id": self.current_tenant_entity_id
            }
        )

        rate_detail = await self.rate_detail_repo.create_rate_detail(create_dto)

        await self._create_rate_document(rate_detail.id)
        await self._create_one_assist_detail(rate_detail.id)

        return CreateRateDetailResponse.model_validate(rate_detail)

    async def _create_rate_document(self, rate_detail_id: int):
        if not self.request_dto.rate_proofs:
            return

        for proof in self.request_dto.rate_proofs:
            create_document_request = CreateRateDocumentRequest.model_validate(
                {**proof.to_dict(), "rate_detail_id": rate_detail_id}
            )
            await CreatRateDocument(request_dto=create_document_request, db_session=self.db_session).run()

    async def _create_one_assist_detail(self, rate_detail_id: int):
        if self.request_dto.rate_one_assist_detail:
            request_dto = CreateRateOneAssistDetailRequest.model_validate(
                {**self.request_dto.rate_one_assist_detail.to_dict(mode='python'), "rate_detail_id": rate_detail_id}
            )

            await CreateRateOneAssistDetail(
                request_dto=request_dto, db_session=self.db_session
            ).run()
