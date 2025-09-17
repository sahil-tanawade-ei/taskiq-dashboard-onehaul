from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.commands.deactivate_current_rate_detail_session import (
    DeactivateCurrentRateDetailSession,
)
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.deactivate_current_rate_detail_session import (
    DeactivateCurrentRateDetailSessionRequest,
    DeactivateCurrentRateDetailSessionResponse,
)

router = RmsApiRouter()


@router.post("/deactivate_current_rate_detail_session", response_model=DeactivateCurrentRateDetailSessionResponse)
async def deactivate_current_rate_detail_session(
        request: Request, request_dto: DeactivateCurrentRateDetailSessionRequest
):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = DeactivateCurrentRateDetailSession(db_session=db_session, request_dto=request_dto)
        return await command.run()
