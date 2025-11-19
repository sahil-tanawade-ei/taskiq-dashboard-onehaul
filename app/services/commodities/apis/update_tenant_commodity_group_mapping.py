from starlette.requests import Request

from app.db.transaction import transaction
from app.services.commodities.commands.create_tenant_commodity_mapping import (
    CreateTenantCommodityMapping,
)
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.update_tenant_commodity_group_mapping import (
    UpdateTenantCommodityMappingRequest,
    UpdateTenantCommodityMappingResponse,
)

router = CommodityApiRouter()


@router.post("/update_tenant_commodity_group_mapping", response_model=UpdateTenantCommodityMappingResponse)
async def update_tenant_commodity_group_mapping(
    request: Request, request_dto: UpdateTenantCommodityMappingRequest
):
    db_session = request.state.db_session
    async with transaction(db_session):
        command = CreateTenantCommodityMapping(request_dto=request_dto, db_session=db_session)
        return await command.run()

