from .search_sea_fcl_freight_rate_card_schema import (
    SearchSeaFclFreightRateCardCreate,
    SearchSeaFclFreightRateCardRead,
)


class CreateSearchSeaFclFreightRateCardRequest(SearchSeaFclFreightRateCardCreate):
    pass


class CreateSearchSeaFclFreightRateCardResponse(SearchSeaFclFreightRateCardRead):
    id: int
    search_id: int
    requirement_id: int
