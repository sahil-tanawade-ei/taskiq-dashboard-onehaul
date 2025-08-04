from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.commands.create_sea_fcl_freight_rate import CreateSeaFclFreightRate
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.create_sea_fcl_freight_rate import (
    CreateSeaFreightRateRequest,
    CreateSeaFreightRateResponse,
)

router = RmsApiRouter()


@router.post("/create_sea_fcl_freight_rate", response_model=CreateSeaFreightRateResponse)
async def create_sea_fcl_freight_rate(request: Request, request_dto: CreateSeaFreightRateRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = CreateSeaFclFreightRate(request=request, request_dto=request_dto, db_session=db_session)
        return await command.run()
