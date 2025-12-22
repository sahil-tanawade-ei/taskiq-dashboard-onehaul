from starlette.requests import Request

from app.services.locations.commands.create_location_cluster import CreateClusterTenantLocation
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.create_location_clusters import (
    CreateClusterTenantLocationRequestDto,
    CreateClusterTenantLocationResponseDto,
)

router = LocationAPIRouter()

@router.post("/create_cluster_tenant_location", response_model=CreateClusterTenantLocationResponseDto)
async def create_cluster_tenant_location(request: Request, request_dto: CreateClusterTenantLocationRequestDto):
    db_session = request.state.db_session
    cmd = CreateClusterTenantLocation(request_dto=request_dto, db_session=db_session)
    return await cmd.run()