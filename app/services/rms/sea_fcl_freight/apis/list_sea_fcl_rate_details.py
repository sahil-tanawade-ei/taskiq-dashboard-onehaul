from starlette.requests import Request

from app.services.rms.sea_fcl_freight.commands.list_sea_fcl_rate_details import (
    ListSeaFclFreightRateDetails,
)
from app.services.rms.sea_fcl_freight.schemas.list_sea_fcl_rate_details_schema import (
    AllFilterFields,
    ListSeaFclDraftRateDetailsRequest,
    ListSeaFclDraftRateDetailsResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/list_sea_fcl_rate_details", response_model=ListSeaFclDraftRateDetailsResponse)
async def list_sea_fcl_rate_details(request: Request, request_dto: ListSeaFclDraftRateDetailsRequest):
    db_session = request.state.db_session
    filters = request_dto.filters or AllFilterFields()

    filters.procuring_entity_id = int(request.state.current_tenant_entity_id)
    request_dto.filters = filters
    command = ListSeaFclFreightRateDetails(request_dto=request_dto, db_session=db_session)
    return await command.run()
