from starlette.requests import Request

from app.db.transaction import transaction
from app.services.locations.commands.update_location_cluster_details import UpdateLocationClusterDetails
from app.services.locations.schemas.update_location_cluster import (
    UpdateLocationClusterDetailRequestDto,
    UpdateLocationClusterDetailResponseDto,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()

@router.post("/update_location_cluster_details", response_model=UpdateLocationClusterDetailResponseDto)
async def update_location_cluster_details(request: Request, request_dto: UpdateLocationClusterDetailRequestDto):
    db_session = request.state.db_session
    
    async with transaction(db_session):
        command = UpdateLocationClusterDetails(request=request, request_dto=request_dto, db_session=db_session)
        return await command.run()
