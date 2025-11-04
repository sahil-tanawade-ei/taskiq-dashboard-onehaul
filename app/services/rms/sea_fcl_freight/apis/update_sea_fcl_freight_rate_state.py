from starlette.requests import Request

from app.services.rms.sea_fcl_freight.commands.update_sea_fcl_freight_rate_state import (
    UpdateSeaFclFreightRateState,
)
from app.services.rms.sea_fcl_freight.schemas.update_sea_fcl_freight_rate_state_schema import (
    UpdateSeaFclFreightRateStateRequest,
    UpdateSeaFclFreightRateStateResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.put("/update_sea_fcl_freight_rate_state", response_model=UpdateSeaFclFreightRateStateResponse)
async def update_sea_fcl_freight_rate_state(request: Request, payload: UpdateSeaFclFreightRateStateRequest):
    db_session = request.state.db_session
    command = UpdateSeaFclFreightRateState(payload, db_session)
    return await command.execute()
