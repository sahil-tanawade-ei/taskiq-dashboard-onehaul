from fastapi import Query
from starlette.requests import Request

from app.services.commodities.commands.get_current_commodity_group_session import (
    GetCurrentCommodityGroupSession,
)
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.get_current_commodity_group_session import (
    GetCurrentCommodityGroupSessionRequest,
    GetCurrentCommodityGroupSessionResponse,
)

router = CommodityApiRouter()


@router.get("/get_current_commodity_group_session", response_model=GetCurrentCommodityGroupSessionResponse)
async def get_current_commodity_group_session(request: Request, commodity_group_id: int = Query(...)):
    db_session = request.state.db_session

    request_dto = GetCurrentCommodityGroupSessionRequest.model_validate(
        {"commodity_group_id": commodity_group_id}
    )

    command = GetCurrentCommodityGroupSession(db_session=db_session, request_dto=request_dto)

    return await command.run()
