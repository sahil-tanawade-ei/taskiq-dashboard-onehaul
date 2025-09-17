from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.rms_enums import RateDetailSessionState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.models.rate_detail_session import RateDetailSession
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.schemas.deactivate_current_rate_detail_session import DeactivateCurrentRateDetailSessionRequest, \
    DeactivateCurrentRateDetailSessionResponse


class DeactivateCurrentRateDetailSession(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: DeactivateCurrentRateDetailSessionRequest):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.rate_detail_session_repo = RateDetailSessionRepository(db_session=db_session)

    async def execute(self) -> DeactivateCurrentRateDetailSessionResponse:
        current_session = await self.rate_detail_session_repo.get_current_by_rate_detail_id(
            rate_detail_id=self.request_dto.rate_detail_id
        )

        if not current_session:
            raise AppValidationError(details={"error": "Current rate detail session not found."})

        if current_session.state == RateDetailSessionState.INACTIVE.value:
            raise AppValidationError(details={"error": "Current rate detail session is already inactive."})

        updated_session = await self.rate_detail_session_repo.update_rate_detail_session_state(
            rate_detail_session_id=current_session.id,
            new_state=RateDetailSessionState.INACTIVE
        )

        return DeactivateCurrentRateDetailSessionResponse.model_validate(updated_session)
