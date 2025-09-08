from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.commands.create_rate_one_assist_detail import CreateRateOneAssistDetail
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.create_rate_one_assist_detail import (
    CreateRateOneAssistDetailRequest,
    CreateRateOneAssistDetailResponse,
)

router = RmsApiRouter()


@router.post('/create_rate_one_assist_detail', response_model=CreateRateOneAssistDetailResponse)
async def create_rate_one_assist_detail(request: Request, request_dto: CreateRateOneAssistDetailRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = CreateRateOneAssistDetail(request=request, request_dto=request_dto, db_session=db_session)
        return await command.run()
