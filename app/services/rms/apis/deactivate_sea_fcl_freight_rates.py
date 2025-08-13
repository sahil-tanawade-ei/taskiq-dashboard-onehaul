from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.commands.deactivate_sea_fcl_freight_rates import DeactivateSeaFclFreightRates
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.deactivate_sea_fcl_freight_rates import (
    DeactivateSeaFclFreightRatesRequest,
    DeactivateSeaFclFreightRatesResponse,
)

router = RmsApiRouter()


@router.patch("/deactivate_sea_fcl_freight_rates", response_model=DeactivateSeaFclFreightRatesResponse)
async def deactivate_sea_fcl_freight_rates(request: Request, request_dto: DeactivateSeaFclFreightRatesRequest):
    db_session = request.state.db_session

    async with  transaction(db_session):
        command = DeactivateSeaFclFreightRates(request_dto=request_dto, db_session=db_session)
        return await command.run()
