from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.extensions.base_schema import BaseSchema
from app.services.searches.search_sea_fcl_freight.schemas.list_rate_cards_schema import (
    ListRateCardsResponseObject,
)


class WeekRange(BaseSchema):
    week_number: int
    start_date: str
    end_date: str


class FiltersConfigRequest(BaseSchema):
    rate_cards: list[ListRateCardsResponseObject] | None = None


class FiltersConfigResponse(BaseSchema):
    week_ranges: list[WeekRange] | None = None
    movement_types: list[SeaFclFreightRateMovementType] | None = None
    operator_ids: list[int] | None = None

