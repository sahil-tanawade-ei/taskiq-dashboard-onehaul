from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.sea_fcl_freight.commands.save_rate_detail import SaveRateDetail
from app.services.rms.sea_fcl_freight.schemas.save_rate_details_schema import (
    SaveRateDetailsRequest,
    SaveRateDetailsResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/save_rate_detail", response_model=SaveRateDetailsResponse)
async def update_sea_fcl_freight_rate(request: Request, request_dto: SaveRateDetailsRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = SaveRateDetail(request_dto=request_dto, db_session=db_session)
        return await command.run()
