from fastapi import Query
from starlette.requests import Request

from app.services.locations.commands.get_current_cluster_mapping_session import (
    GetCurrentClusterLocationSession,
)
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.get_current_location_cluster_mapping_session import (
    GetCurrentClusterLocationSessionRequest,
    GetCurrentClusterLocationSessionResponse,
)

router = LocationAPIRouter()


@router.get("/get_current_cluster_mapping_session", response_model=GetCurrentClusterLocationSessionResponse)
async def get_current_cluster_mapping_session(request: Request, cluster_id: int = Query(...)):
    db_session = request.state.db_session

    request_dto = GetCurrentClusterLocationSessionRequest.model_validate(
        {"cluster_id": cluster_id}
    )

    command = GetCurrentClusterLocationSession(db_session=db_session, request_dto=request_dto)

    return await command.run()
