from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.commands.update_sea_fcl_freight_rate import UpdateSeaFclFreightRate
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.update_sea_fcl_freight_rate import (
    UpdateSeaFclFreightRateRequest,
    UpdateSeaFclFreightRateResponse,
)

router = RmsApiRouter()


@router.put("/update_sea_fcl_freight_rate", response_model=UpdateSeaFclFreightRateResponse)
async def update_sea_fcl_freight_rate(request: Request, request_dto: UpdateSeaFclFreightRateRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = UpdateSeaFclFreightRate(request_dto=request_dto, db_session=db_session)
        return await command.run()
