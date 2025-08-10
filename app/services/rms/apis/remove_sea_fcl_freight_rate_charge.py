from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.commands.remove_sea_fcl_freight_rate_charge import (
    RemoveSeaFclFreightRateCharge,
)
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.remove_sea_fcl_freight_rate_charge import (
    RemoveSeaFclFreightRateChargeRequest,
    RemoveSeaFclFreightRateChargeResponse,
)

router = RmsApiRouter()


@router.patch("/remove_sea_fcl_freight_rate_charge", response_model=RemoveSeaFclFreightRateChargeResponse)
async def remove_sea_fcl_freight_rate_charge(request: Request, request_dto: RemoveSeaFclFreightRateChargeRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = RemoveSeaFclFreightRateCharge(request_dto=request_dto, db_session=db_session)

        return await command.run()
