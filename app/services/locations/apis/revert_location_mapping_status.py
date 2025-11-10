from starlette.requests import Request

from app.db.transaction import transaction
from app.services.locations.commands.revert_location_mapping_status import (
    RevertLocationMappingCommand,
)
from app.services.locations.schemas.revert_location_mapping_status import (
    RevertLocationMappingRequest,
    RevertLocationMappingResponse,
)
from app.services.locations.location_api_router import LocationAPIRouter

router = LocationAPIRouter()


@router.patch("/revert_location_mapping_status", response_model=RevertLocationMappingResponse)
async def revert_location_mapping_status(request: Request, request_dto: RevertLocationMappingRequest):
    db_session = request.state.db_session

    async with  transaction(db_session):
        command = RevertLocationMappingCommand(request_dto=request_dto, db_session=db_session)
        return await command.run()
