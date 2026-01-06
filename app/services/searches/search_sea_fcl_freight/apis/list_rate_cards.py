from starlette.requests import Request

from app.services.searches.search_sea_fcl_freight.commands.list_rate_cards import ListRateCards
from app.services.searches.search_sea_fcl_freight.schemas.list_rate_cards_schema import (
    ListRateCardsRequest, ListRateCardsResponse,
)
from app.services.searches.search_sea_fcl_freight.search_sea_fcl_freight_api_router import (
    SearchSeaFclFreightApiRouter,
)

router = SearchSeaFclFreightApiRouter()


@router.post("/list_rate_cards", response_model=ListRateCardsResponse)
async def list_rate_cards(request: Request, request_dto: ListRateCardsRequest):
    db_session = request.state.db_session
    result = await ListRateCards(request_dto=request_dto, db_session=db_session).run()
    return result
