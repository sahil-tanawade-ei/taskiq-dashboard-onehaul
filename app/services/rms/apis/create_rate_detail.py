from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.commands.create_rate_detail import CreateRateDetail
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.create_rate_detail import (
    CreateRateDetailRequest,
    CreateRateDetailResponse,
)

router = RmsApiRouter()


@router.post("/create_rate_detail", response_model=CreateRateDetailResponse)
async def create_rate_detail(request: Request, request_dto: CreateRateDetailRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = CreateRateDetail(request=request, request_dto=request_dto, db_session=db_session)
        return await command.run()
