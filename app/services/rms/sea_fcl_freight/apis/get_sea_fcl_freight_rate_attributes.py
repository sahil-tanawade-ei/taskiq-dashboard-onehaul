from fastapi import Query
from starlette.requests import Request

from app.services.rms.sea_fcl_freight.commands.get_sea_fcl_freight_rate_attributes import (
    GetSeaFclFreightRateAttributes,
)
from app.services.rms.sea_fcl_freight.schemas.get_sea_fcl_freight_rate_attributes import (
    GetSeaFclFreightRateAttributesRequest,
    GetSeaFclFreightRateAttributesResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.get("/get_sea_fcl_freight_rate_attributes", response_model=GetSeaFclFreightRateAttributesResponse)
async def get_sea_fcl_freight_rate_attributes(
        request: Request, sea_fcl_freight_rate_id: int = Query()
) -> GetSeaFclFreightRateAttributesResponse:
    db_session = request.state.db_session
    dto = GetSeaFclFreightRateAttributesRequest.model_validate({"sea_fcl_freight_rate_id": sea_fcl_freight_rate_id})
    command = GetSeaFclFreightRateAttributes(request_dto=dto, db_session=db_session)
    return await command.run()
