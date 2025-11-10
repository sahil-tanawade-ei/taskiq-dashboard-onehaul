from starlette.requests import Request

from app.services.locations.commands.list_location_clusters import (
    ListLocationClusters,
)
from app.services.locations.schemas.list_location_clusters import (
    ListLocationClustersRequestDto,
    ListLocationClustersResponseDto,
)
from app.services.locations.location_api_router import LocationAPIRouter

router = LocationAPIRouter()


@router.post("/list_location_clusters", response_model=ListLocationClustersResponseDto)
async def list_location_clusters(request: Request, request_dto: ListLocationClustersRequestDto):
    db_session = request.state.db_session

    command = ListLocationClusters(request= request,request_dto=request_dto, db_session=db_session)
    return await command.run()
