from starlette.requests import Request

from app.db.transaction import transaction
from app.services.commodities.commands.create_tenant_commodity_mapping import (
    CreateTenantCommodityMapping,
)
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.create_tenant_commodity_mapping import (
    CreateTenantCommodityMappingRequest,
    CreateTenantCommodityMappingResponse,
)

router = CommodityApiRouter()


# @router.post("/create_tenant_commodity_mapping", response_model=CreateTenantCommodityMappingResponse)
@router.post("/create_tenant_commodity_mapping")
async def create_tenant_commodity_mapping(
    request: Request, request_dto: CreateTenantCommodityMappingRequest
):
    db_session = request.state.db_session
    async with transaction(db_session):
        command = CreateTenantCommodityMapping(request_dto=request_dto, db_session=db_session)
        return await command.run()

