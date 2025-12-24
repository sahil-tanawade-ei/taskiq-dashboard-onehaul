from starlette.requests import Request

from app.db.transaction import transaction
from app.services.commodities.commands.deactivate_commodity_group import (
    DeactivateCommoodityGroup,
)
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.deactivate_commodity_group import (
    DeactivateCommodityGroupRequest,
    DeactivateCommodityGroupResponse,
)

router = CommodityApiRouter()


@router.patch("/deactivate_commodity_group", response_model=DeactivateCommodityGroupResponse)
async def deactivate_commodity_group(request: Request, request_dto: DeactivateCommodityGroupRequest):
    db_session = request.state.db_session

    async with  transaction(db_session):
        command = DeactivateCommoodityGroup(request_dto=request_dto, db_session=db_session)
        return await command.run()
