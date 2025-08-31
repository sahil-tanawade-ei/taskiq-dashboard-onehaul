from starlette.requests import Request

from app.services.rms.commands.list_sea_fcl_freight_rates import ListSeaFclFreightRates
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.list_sea_fcl_freight_rates import (
    ListSeaFclFreightRateRequest,
    ListSeaFclFreightRateResponse,
)

router = RmsApiRouter()


@router.post("/list_sea_fcl_freight_rates", response_model=ListSeaFclFreightRateResponse)
async def list_sea_fcl_freight_rates(request: Request, request_dto: ListSeaFclFreightRateRequest):
    db_session = request.state.db_session

    command = ListSeaFclFreightRates(request=request, request_dto=request_dto, db_session=db_session)
    return await command.run()
