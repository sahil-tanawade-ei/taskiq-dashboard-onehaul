from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.commands.update_rate_detail import UpdateRateDetail
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.update_rate_detail import (
    UpdateRateDetailRequest,
    UpdateRateDetailResponse,
)

router = RmsApiRouter()


@router.put("/update_rate_detail", response_model=UpdateRateDetailResponse)
async def update_rate_detail(request: Request, request_dto: UpdateRateDetailRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = UpdateRateDetail(request_dto=request_dto, db_session=db_session)
        return await command.run()
