from http.client import responses
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.sea_fcl_freight.commands.check_sea_fcl_freight_rate_conflict import CheckSeaFclFreightRateConflict
from app.services.rms.sea_fcl_freight.schemas.check_sea_fcl_freight_rate_conflict import \
    CheckSeaFclFreightRateConflictRequest, CheckSeaFclFreightRateConflictResponse

router = RmsApiRouter()


@router.post("/check_sea_fcl_freight_rate_conflict", response_model=CheckSeaFclFreightRateConflictResponse)
async def check_sea_fcl_freight_rate_conflict(request: Request, request_dto: CheckSeaFclFreightRateConflictRequest):
    db_session: AsyncSession = request.state.db_session

    async with transaction(db_session):
        command = CheckSeaFclFreightRateConflict(
            request=request,
            sea_fcl_freight_rate_id=request_dto.sea_fcl_freight_rate_id,
            db_session=db_session,
        )

        response = await command.run()

        return CheckSeaFclFreightRateConflictResponse.model_validate(response)
