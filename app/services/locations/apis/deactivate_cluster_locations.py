from starlette.requests import Request

from app.db.transaction import transaction
from app.services.locations.commands.deactivate_cluster_location import (
    DeactivateClusterLocation,
)
from app.services.locations.schemas.deactivate_cluster_location import (
    DeactivateClusterLocationRequest,
    DeactivateClusterLocationResponse,
)
from app.services.locations.location_api_router import LocationAPIRouter

router = LocationAPIRouter()


@router.patch("/deactivate_cluster_locations", response_model=DeactivateClusterLocationResponse)
async def deactivate_cluster_locations(request: Request, request_dto: DeactivateClusterLocationRequest):
    db_session = request.state.db_session

    async with  transaction(db_session):
        command = DeactivateClusterLocation(request_dto=request_dto, db_session=db_session)
        return await command.run()
