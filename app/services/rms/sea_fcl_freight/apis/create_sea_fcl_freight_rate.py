from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate import (
    CreateSeaFclFreightRate,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate import (
    CreateSeaFreightRateRequest,
    CreateSeaFreightRateResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()

@router.post("/create_sea_fcl_freight_rate", response_model=CreateSeaFreightRateResponse)
async def create_sea_fcl_freight_rate(request: Request, request_dto: CreateSeaFreightRateRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        request_dto.current_tenant = request.state.current_tenant
        command = CreateSeaFclFreightRate( request_dto=request_dto, db_session=db_session)
        return await command.run()
