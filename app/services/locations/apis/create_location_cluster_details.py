from starlette.requests import Request

from app.db.transaction import transaction
from app.services.locations.commands.create_location_cluster_details import CreateLocationClusterDetails
from app.services.locations.schemas.create_location_cluster_details import (
    CreateLocationClusterDetailRequestDto,
    CreateLocationClusterDetailResponseDto,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()

@router.post("/create_location_cluster_details", response_model=CreateLocationClusterDetailResponseDto)
async def create_location_cluster_detail(request: Request, request_dto: CreateLocationClusterDetailRequestDto):
    db_session = request.state.db_session
    
    async with transaction(db_session):
        command = CreateLocationClusterDetails(request=request, request_dto=request_dto, db_session=db_session)
        return await command.run()
