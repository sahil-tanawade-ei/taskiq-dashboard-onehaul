from starlette.requests import Request

from app.services.rms.commands.list_rate_source_id import (
    ListRateSourceID,
)
from app.services.rms.schemas.list_rate_source_id import (
    ListRateSourceIDRequest,
    ListRateSourceIDResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/list_rate_source_id", response_model=ListRateSourceIDResponse)
async def list_rate_source_id(request: Request, request_dto: ListRateSourceIDRequest):
    db_session = request.state.db_session

    command = ListRateSourceID(request=request, request_dto=request_dto, db_session=db_session)
    return await command.run()
