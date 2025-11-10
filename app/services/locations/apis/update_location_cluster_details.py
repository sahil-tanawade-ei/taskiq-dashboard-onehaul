from starlette.requests import Request

from app.db.transaction import transaction
from app.services.locations.commands.update_location_cluster_details import (
    UpdateLocationClusterDetails,
)
from app.services.locations.location_api_router import LocationAPIRouter
from app.services.locations.schemas.update_location_cluster import (
    UpdateLocationClusterDetailRequestDto,
    UpdateLocationClusterDetailResponseDto,
)

router = LocationAPIRouter()

@router.post("/update_location_cluster_details", response_model=UpdateLocationClusterDetailResponseDto)
async def update_location_cluster_details(request: Request, request_dto: UpdateLocationClusterDetailRequestDto):
    db_session = request.state.db_session
    
    async with transaction(db_session):
        command = UpdateLocationClusterDetails(request=request, request_dto=request_dto, db_session=db_session)
        return await command.run()
