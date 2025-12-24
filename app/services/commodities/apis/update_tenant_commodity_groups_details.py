from starlette.requests import Request

from app.db.transaction import transaction
from app.services.commodities.commands.update_tenant_commodity_groups_details import (
    UpdateCommodityGroupDetails,
)
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.update_tenant_commodity_groups_details import (
    UpdateCommodityGroupDetailRequestDto,
    UpdateCommodityGroupDetailResponseDto,
)

router = CommodityApiRouter()

@router.post("/update_tenant_commodity_groups_details", response_model=UpdateCommodityGroupDetailResponseDto)
async def update_tenant_commodity_groups_details(request: Request, request_dto: UpdateCommodityGroupDetailRequestDto):
    db_session = request.state.db_session
    
    async with transaction(db_session):
        command = UpdateCommodityGroupDetails(request=request, request_dto=request_dto, db_session=db_session)
        return await command.run()
