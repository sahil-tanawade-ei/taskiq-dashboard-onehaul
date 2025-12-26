from starlette.requests import Request

from app.db.transaction import transaction
from app.services.commodities.commands.create_tenant_commodity_groups_details import (
    CreateCommodityGroupDetails,
)
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.create_tenant_commodity_groups_details import (
    CreateCommodityGroupDetailRequestDto,
    CreateCommodityGroupDetailResponseDto,
)

router = CommodityApiRouter()

@router.post("/create_tenant_commodity_groups_details", response_model=CreateCommodityGroupDetailResponseDto)
async def create_tenant_commodity_groups_details(request: Request, request_dto: CreateCommodityGroupDetailRequestDto):
    db_session = request.state.db_session
    
    async with transaction(db_session):
        request_dto.added_by_user_id = request.state.current_user["id"]
        request_dto.tenant_entity_id = request.state.current_tenant_entity_id
        command = CreateCommodityGroupDetails(request=request, request_dto=request_dto, db_session=db_session)
        return await command.run()
