from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_rate_card_schema import (
    SearchSeaFclFreightRateCardRead,
    SearchSeaFclFreightRateCardUpdate,
)


class UpdateSearchSeaFclFreightRateCardRequest(SearchSeaFclFreightRateCardUpdate):
    pass

class UpdateSearchSeaFclFreightRateCardResponse(SearchSeaFclFreightRateCardRead):
    pass
