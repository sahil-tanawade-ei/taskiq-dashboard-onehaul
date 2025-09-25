from starlette.requests import Request

from app.db.transaction import transaction
from app.services.rms.sea_fcl_freight.commands.resolve_sea_fcl_freight_rate_conflict import (
    ResolveSeaFclFreightRateConflict,
)
from app.services.rms.sea_fcl_freight.schemas.resolve_sea_fcl_freight_rate_conflict import (
    ResolveSeaFclFreightRateConflictRequest,
    ResolveSeaFclFreightRateConflictResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/resolve_sea_fcl_freight_rate_conflict", response_model=ResolveSeaFclFreightRateConflictResponse)
async def resolve_sea_fcl_freight_rate_conflict(request: Request, request_dto: ResolveSeaFclFreightRateConflictRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = ResolveSeaFclFreightRateConflict(request=request, request_dto=request_dto, db_session=db_session)
        return await command.run()
