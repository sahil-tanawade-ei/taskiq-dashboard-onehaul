from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate_attributes import (
    CreateSeaFclFreightRateAttributes,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_attributes import (
    CreateSeaFclFreightRateAttributesRequest,
    CreateSeaFclFreightRateAttributesResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/create_sea_fcl_freight_rate_attributes", response_model=CreateSeaFclFreightRateAttributesResponse)
async def create_sea_fcl_freight_rate_attributes(
        request: Request, request_dto: CreateSeaFclFreightRateAttributesRequest
) -> CreateSeaFclFreightRateAttributesResponse:
    db_session = request.state.db_session

    async with transaction(db_session):
        current_tenant_id = request.state.current_tenant.id
        request_dto.current_tenant_id = current_tenant_id
        command = CreateSeaFclFreightRateAttributes(request_dto=request_dto, db_session=db_session)
        return await command.run()
