from fastapi import Query
from starlette.requests import Request

from app.services.rms.sea_fcl_freight.commands.get_sea_fcl_freight_rate import GetSeaFclFreightRate
from app.services.rms.sea_fcl_freight.schemas.get_sea_fcl_freight_rate import (
    GetSeaFclFreightRateRequest,
    GetSeaFclFreightRateResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.get("/get_sea_fcl_freight_rate", response_model=GetSeaFclFreightRateResponse)
async def get_sea_fcl_freight_rate(request: Request, sea_fcl_freight_rate_id: int = Query()):
    request_dto = GetSeaFclFreightRateRequest(id=sea_fcl_freight_rate_id)
    command = GetSeaFclFreightRate(request_dto=request_dto, db_session=request.state.db_session)

    return await command.execute()
