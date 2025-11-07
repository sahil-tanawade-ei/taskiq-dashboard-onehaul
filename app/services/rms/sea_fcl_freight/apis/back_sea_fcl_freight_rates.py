from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.sea_fcl_freight.commands.back_sea_fcl_freight_rates import (
    BackSeaFclFreightRates,
)
from app.services.rms.sea_fcl_freight.schemas.back_sea_fcl_freight_rates_schema import (
    BackSeaFclFreightRatesRequest,
    BackSeaFclFreightRatesResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/back_sea_fcl_freight_rates", response_model=BackSeaFclFreightRatesResponse)
async def back_sea_fcl_freight_rates(request: Request, request_dto: BackSeaFclFreightRatesRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = BackSeaFclFreightRates(request_dto=request_dto, db_session=db_session)
        return await command.run()
