from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.sea_fcl_freight.commands.update_sea_fcl_freight_rate_details import (
    UpdateSeaFclFreightRateDetails,
)
from app.services.rms.sea_fcl_freight.schemas.update_sea_fcl_freight_rate_details_schema import (
    UpdateSeaFclFreightRateDetailRequest,
    UpdateSeaFclFreightRateDetailResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.put("/update_sea_fcl_freight_rate_details", response_model=UpdateSeaFclFreightRateDetailResponse)
async def update_sea_fcl_freight_rate_details(
        request: Request, request_dto: UpdateSeaFclFreightRateDetailRequest
):
    db_session = request.state.db_session

    async with transaction(session=db_session):
        command = UpdateSeaFclFreightRateDetails(request_dto=request_dto, db_session=db_session)
        return await command.run()
