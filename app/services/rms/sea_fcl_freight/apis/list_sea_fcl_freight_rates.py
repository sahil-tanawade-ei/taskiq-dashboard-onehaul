from starlette.requests import Request

from app.services.rms.sea_fcl_freight.commands.list_sea_fcl_freight_rates import (
    ListSeaFclFreightRates,
)
from app.services.rms.sea_fcl_freight.schemas.list_sea_fcl_freight_rates import (
    ListSeaFclFreightRateRequest,
    ListSeaFclFreightRateResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/list_sea_fcl_freight_rates", response_model=ListSeaFclFreightRateResponse)
async def list_sea_fcl_freight_rates(request: Request, request_dto: ListSeaFclFreightRateRequest):
    db_session = request.state.db_session

    request_dto.current_entity_id = int(request.state.current_tenant_entity_id)

    command = ListSeaFclFreightRates( request_dto=request_dto, db_session=db_session)
    return await command.run()
