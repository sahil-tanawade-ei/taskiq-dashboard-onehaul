from fastapi import Query
from starlette.requests import Request

from app.services.searches.search_sea_fcl_freight.commands.get_rate_card import GetRateCard
from app.services.searches.search_sea_fcl_freight.schemas.get_rate_card_schema import (
    GetRateCardRequest,
)
from app.services.searches.search_sea_fcl_freight.search_sea_fcl_freight_api_router import (
    SearchSeaFclFreightApiRouter,
)

router = SearchSeaFclFreightApiRouter()


@router.get("/get_rate_card")
async def get_rate_card(request: Request, rate_card_id: int | None = Query(default=None)):
    db_session = request.state.db_session
    dto = GetRateCardRequest(rate_card_id=rate_card_id)
    response = await GetRateCard(request_dto=dto, db_session=db_session).run()
    return response
