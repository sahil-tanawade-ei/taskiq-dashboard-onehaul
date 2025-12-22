from fastapi import Query
from starlette.requests import Request

from app.constants.enums.location_enums import ClusterViewMode
from app.services.locations.commands.get_location_cluster_details import GetLocationClusterDetails
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.get_location_cluster_details import (
    GetLocationClusterDetailsRequest,
    GetLocationClusterDetailsResponse,
)

router = LocationAPIRouter()

@router.get("/get_location_cluster_details", response_model=GetLocationClusterDetailsResponse)
async def get_location_cluster_details(request: Request, location_cluster_id: int = Query(), mode: ClusterViewMode = Query(ClusterViewMode.VIEW)):
    request_dto = GetLocationClusterDetailsRequest(id=location_cluster_id, mode=mode)
    command = GetLocationClusterDetails(request=request,request_dto=request_dto, db_session=request.state.db_session)

    return await command.execute()
