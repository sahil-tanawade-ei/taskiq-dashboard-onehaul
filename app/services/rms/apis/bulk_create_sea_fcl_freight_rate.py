from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.commands.bulk_create_sea_fcl_freight_rate import BulkCreateSeaFclFreightRate
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.bulk_create_sea_fcl_freight_rate import (
    BulkCreateSeaFclFreightRateRequest,
    BulkCreateSeaFclFreightRateResponse,
)

router = RmsApiRouter()


@router.post("/bulk_create_sea_fcl_freight_rate", response_model=BulkCreateSeaFclFreightRateResponse)
async def bulk_create_sea_fcl_freight_rate(request: Request, request_dto: BulkCreateSeaFclFreightRateRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = BulkCreateSeaFclFreightRate(request=request, request_dto=request_dto, db_session=db_session)
        return await command.run()
