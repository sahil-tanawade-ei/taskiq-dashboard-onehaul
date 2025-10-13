from starlette.requests import Request
from fastapi import HTTPException, Query
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter
from app.services.rms.sea_fcl_freight.schemas.get_sea_fcl_freight_rate_stats_schema import (
    GetSeaFclFreightRateStatsRequest,
    GetSeaFclFreightRateStatsResponse,
)
from app.services.rms.sea_fcl_freight.commands.get_sea_fcl_freight_rate_stats import (
    GetSeaFclFreightRateStats,
)

router = SeaFclFreightApiRouter()


@router.get("/get_sea_fcl_freight_rate_stats", response_model=GetSeaFclFreightRateStatsResponse)
async def get_sea_fcl_freight_rate_stats(request: Request, rate_detail_id: str = Query(...)):
    db_session = request.state.db_session
    req = GetSeaFclFreightRateStatsRequest(rate_detail_id=int(rate_detail_id))
    command = GetSeaFclFreightRateStats(req, db_session)
    return await command.execute()
