from fastapi import Query
from starlette.requests import Request

from app.services.rms.commands.get_current_rate_detail_session import GetCurrentRateDetailSession
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.get_current_rate_detail_session import (
    GetCurrentRateDetailSessionRequest,
    GetCurrentRateDetailSessionResponse,
)

router = RmsApiRouter()


@router.get("/get_current_rate_detail_session", response_model=GetCurrentRateDetailSessionResponse)
async def get_current_rate_detail_session(request: Request, rate_detail_id: int = Query(...), charge_codes_required: bool = Query(False)):
    db_session = request.state.db_session

    request_dto = GetCurrentRateDetailSessionRequest.model_validate(
        {"rate_detail_id": rate_detail_id, "charge_codes_required": charge_codes_required}
    )

    command = GetCurrentRateDetailSession(db_session=db_session, request_dto=request_dto)

    return await command.run()
