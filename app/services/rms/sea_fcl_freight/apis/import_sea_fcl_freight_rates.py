from starlette.requests import Request
from fastapi import Query

from app.services.rms.sea_fcl_freight.schemas.import_sea_fcl_freight_rates_schema import ImportSeaFclFreightRatesRequest, ImportSeaFclFreightRatesResponse
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter
from app.services.rms.sea_fcl_freight.commands.import_sea_fcl_freight_rates import ImportSeaFclFreightRates
router = SeaFclFreightApiRouter()


@router.post("/import_sea_fcl_freight_rates", response_model=ImportSeaFclFreightRatesResponse)
async def import_sea_fcl_freight_rates(request: Request, request_dto: ImportSeaFclFreightRatesRequest):
    db_session = request.state.db_session
    command = ImportSeaFclFreightRates(request_dto, db_session)
    return await command.run()
