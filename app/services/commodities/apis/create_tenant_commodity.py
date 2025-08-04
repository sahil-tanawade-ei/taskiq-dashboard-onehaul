from starlette.requests import Request

from app.db.transaction import transaction
from app.services.commodities.commands.create_tenant_commodity import CreateTenantCommodity
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.create_tenant_commodity import (
    CreateTenantCommodityRequest,
    CreateTenantCommodityResponse,
)

router = CommodityApiRouter()


@router.post("/create_tenant_commodity", response_model=CreateTenantCommodityResponse)
async def create_tenant_commodity(request: Request, request_dto: CreateTenantCommodityRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = CreateTenantCommodity(request_dto=request_dto, db_session=db_session)
        return await command.run()
