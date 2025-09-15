from starlette.requests import Request

from app.services.rms.sea_fcl_freight.commands.bulk_validate_sea_fcl_freight_rates import BulkValidateSeaFclFreightRates
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import \
    BulkValidateSeaFclFreightRatesResponse, BulkValidateSeaFclFreightRatesRequest
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/bulk_validate_sea_fcl_freight_rates", response_model=BulkValidateSeaFclFreightRatesResponse)
async def bulk_validate_sea_fcl_freight_rates(request: Request, request_dto: BulkValidateSeaFclFreightRatesRequest):
    db_session = request.state.db_session
    command = BulkValidateSeaFclFreightRates(db_session=db_session, request_dto=request_dto)

    return await command.run()
