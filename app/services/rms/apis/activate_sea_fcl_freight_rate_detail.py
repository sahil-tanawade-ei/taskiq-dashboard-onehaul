from starlette.requests import Request

from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.activate_sea_fcl_freight_rate_detail_schema import ActivateSeaFclFreightRateDetailRequest, ActivateSeaFclFreightRateDetailResponse
from app.services.rms.commands.activate_sea_fcl_freight_rate_detail import ActivateSeaFclFreightRateDetail

router = RmsApiRouter()

@router.post("/activate_sea_fcl_freight_rate_detail", response_model=ActivateSeaFclFreightRateDetailResponse)
async def activate_sea_fcl_freight_rate_detail(request: Request, request_dto: ActivateSeaFclFreightRateDetailRequest):
    db_session = request.state.db_session
    command = ActivateSeaFclFreightRateDetail(request_dto=request_dto, db_session=db_session)
    response = await command.run()
    return response

