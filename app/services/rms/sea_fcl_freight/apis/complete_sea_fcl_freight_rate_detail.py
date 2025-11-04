from starlette.requests import Request

from app.services.rms.sea_fcl_freight.commands.complete_sea_fcl_freight_rate_detail import (
    CompleteSeaFclFreightRateDetail,
)
from app.services.rms.sea_fcl_freight.schemas.complete_sea_fcl_freight_rate_detail_schema import (
    CompleteSeaFclFreightRateDetailRequest,
    CompleteSeaFclFreightRateDetailResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()

@router.post("/complete_sea_fcl_freight_rate_detail", response_model=CompleteSeaFclFreightRateDetailResponse)
async def complete_sea_fcl_freight_rate_detail(request: Request, request_dto: CompleteSeaFclFreightRateDetailRequest):
    db_session = request.state.db_session
    command = CompleteSeaFclFreightRateDetail(request=request, request_dto=request_dto, db_session=db_session)
    response = await command.run()
    return response

