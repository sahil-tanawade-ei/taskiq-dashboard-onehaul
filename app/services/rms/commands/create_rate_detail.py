from sqlalchemy.ext.asyncio.session import AsyncSession
from starlette.requests import Request

from app.constants.enums.rms_enums import (
    RateAdditionMode,
    RateDetailSessionDataFormat,
    RateDetailSessionSessionType,
    RateDetailSessionState,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.commands.create_rate_document import CreatRateDocument
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.create_rate_detail import (
    CreateRateDetailRequest,
    CreateRateDetailResponse,
)
from app.services.rms.schemas.create_rate_detail_session import (
    CreateRateDetailSessionRequest,
    CreateRateDetailSessionResponse,
)
from app.services.rms.schemas.create_rate_document import CreateRateDocumentRequest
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

        rate_detail_session = await self._create_rate_detail_session(rate_detail.id)

        response = CreateRateDetailResponse.model_validate(rate_detail)
        if rate_detail_session:
            response.rate_detail_session_id = rate_detail_session.id
        return response

    async def _create_rate_document(self, rate_detail_id: int):
        if not self.request_dto.rate_proofs:
            return

        for proof in self.request_dto.rate_proofs:
            create_document_request = CreateRateDocumentRequest.model_validate(
                {**proof.to_dict(), "rate_detail_id": rate_detail_id}
            )
            await CreatRateDocument(request_dto=create_document_request, db_session=self.db_session).run()

    async def _create_rate_detail_session(self, rate_detail_id: int) -> CreateRateDetailSessionResponse:
        if self.request_dto.rate_addition_mode not in (
                RateAdditionMode.BULK_ADD.value, RateAdditionMode.MANUAL_BULK_ADD.value
        ):
            return

        rate_detail_session_request = self.request_dto.rate_detail_session_request

        content = {"data": {"url": None}}
        stats = {}
        state = RateDetailSessionState.IN_PROGRESS.value
        is_validated = False

        if rate_detail_session_request:
            content = rate_detail_session_request.content
            stats = rate_detail_session_request.stats
            state = rate_detail_session_request.state
            is_validated = rate_detail_session_request.state

        request_dto = CreateRateDetailSessionRequest.model_validate(
            {
                "rate_detail_id": rate_detail_id,
                "session_type": RateDetailSessionSessionType.INITIAL.value,
                "data_format": RateDetailSessionDataFormat.CSV.value,
                "state": state,
                "content": content,
                "stats": stats,
                is_validated: is_validated
            }
        )

        return await CreateRateDetailSession(
            db_session=self.db_session, request_dto=request_dto
        ).run()
