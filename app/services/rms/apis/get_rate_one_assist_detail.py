from fastapi import Query
from starlette.requests import Request

from app.services.rms.commands.get_rate_one_assist_detail import GetRateOneAssistDetail
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.get_rate_one_assist_detail import (
    GetRateOneAssistDetailRequest,
    GetRateOneAssistDetailResponse,
)

router = RmsApiRouter()


@router.get("/get_rate_one_assist_detail", response_model=GetRateOneAssistDetailResponse)
async def get_rate_one_assist_detail(
        request: Request, rate_detail_id: int = Query(...),
) -> GetRateOneAssistDetailResponse:
    db_session = request.state.db_session

    request_dto = GetRateOneAssistDetailRequest(rate_detail_id=rate_detail_id)

    command = GetRateOneAssistDetail(request_dto=request_dto, db_session=db_session)

    return await command.run()
