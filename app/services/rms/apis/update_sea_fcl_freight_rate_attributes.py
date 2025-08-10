from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.commands.update_sea_fcl_freight_rate_attributes import (
    UpdateSeaFclFreightRateAttributes,
)
from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.update_sea_fcl_freight_rate_attributes import (
    UpdateSeaFclFreightRateAttributesRequest,
    UpdateSeaFclFreightRateAttributesResponse,
)

router = RmsApiRouter()


@router.put("/update_sea_fcl_freight_rate_attributes", response_model=UpdateSeaFclFreightRateAttributesResponse)
async def update_sea_fcl_freight_rate_charge_attributes(
        request: Request, request_dto: UpdateSeaFclFreightRateAttributesRequest
):
    db_session = request.state.db_session

    async with transaction(session=db_session):
        command = UpdateSeaFclFreightRateAttributes(request_dto=request_dto, db_session=db_session)
        return await command.run()
