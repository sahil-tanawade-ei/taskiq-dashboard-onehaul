from starlette.requests import Request

from app.services.rms.sea_fcl_freight.commands.fetch_sea_fcl_sample_rates import (
    FetchSeaFclSampleRates,
)
from app.services.rms.sea_fcl_freight.schemas.fetch_sea_fcl_sample_rates_schema import (
    FetchSeaFclSampleRatesRequest,
    FetchSeaFclSampleRatesResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/fetch_sea_fcl_sample_rates", response_model=FetchSeaFclSampleRatesResponse)
async def fetch_sea_fcl_sample_rates(
        request: Request, request_dto: FetchSeaFclSampleRatesRequest
) -> FetchSeaFclSampleRatesResponse:
    db_session = request.state.db_session

    return await FetchSeaFclSampleRates(request_dto=request_dto, db_session=db_session).run()
