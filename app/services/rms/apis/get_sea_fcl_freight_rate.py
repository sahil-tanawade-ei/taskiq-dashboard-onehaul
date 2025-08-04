from fastapi import Query
from starlette.requests import Request

from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.get_sea_fcl_freight_rate import GetSeaFclFreightRateResponse
from app.services.rms.commands.get_sea_fcl_freight_rate import GetSeaFclFreightRate
from app.services.rms.schemas.get_sea_fcl_freight_rate import GetSeaFclFreightRateRequest

router = RmsApiRouter()


@router.get("/get_sea_fcl_freight_rate", response_model=GetSeaFclFreightRateResponse)
async def get_sea_fcl_freight_rate(request: Request, sea_fcl_freight_rate_id: int = Query()):
    request_dto = GetSeaFclFreightRateRequest(id=sea_fcl_freight_rate_id)
    command = GetSeaFclFreightRate(request_dto=request_dto, db_session=request.state.db_session)

    return await command.execute()
