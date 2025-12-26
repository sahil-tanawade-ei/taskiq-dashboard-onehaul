from starlette.requests import Request

from app.db.transaction import transaction
from app.services.locations.commands.deactivate_cluster import (
    DeactivateCluster,
)
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.deactivate_cluster import (
    DeactivateClusterRequest,
    DeactivateClusterResponse,
)

router = LocationAPIRouter()


@router.patch("/deactivate_cluster", response_model=DeactivateClusterResponse)
async def deactivate_cluster(request: Request, request_dto: DeactivateClusterRequest):
    db_session = request.state.db_session

    async with  transaction(db_session):
        command = DeactivateCluster(request_dto=request_dto, db_session=db_session)
        return await command.run()
