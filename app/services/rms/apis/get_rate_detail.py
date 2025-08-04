from fastapi import Query
from starlette.requests import Request

from app.services.rms.commands.get_rate_detail import GetRateDetail
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.get_rate_detail import GetRateDetailRequest, GetRateDetailResponse

router = RmsApiRouter()


@router.get("/get_rate_detail", response_model=GetRateDetailResponse)
async def get_rate_detail(request: Request, rate_detail_id: int = Query()):
    db_session = request.state.db_session
    request_dto = GetRateDetailRequest(id=rate_detail_id)
    command = GetRateDetail(request_dto=request_dto, db_session=db_session)
    return await command.run()
