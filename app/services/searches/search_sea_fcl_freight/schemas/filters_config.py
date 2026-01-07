import re
from datetime import datetime

from pydantic import computed_field
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.extensions.base_schema import BaseSchema
from app.services.operators.schemas.tenant_operator import TenantOperatorRead
from app.services.searches.search_sea_fcl_freight.schemas.list_rate_cards_schema import (
    ListRateCardsResponseObject,
)


class WeekRange(BaseSchema):
    week_number: int
    start_date: str
    end_date: str


class FiltersConfigRequest(BaseSchema):
    requirement_id: int


class ValidityDateRange(BaseSchema):
    max_validity_date: datetime
    min_validity_date: datetime


class PriceRange(BaseSchema):
    min_price: float
    max_price: float


class FiltersConfigResponse(BaseSchema):
    week_ranges: list[WeekRange] | None = None
    movement_types: list[SeaFclFreightRateMovementType] | None = None
    operators: list[TenantOperatorRead] | None = []
    date_range: ValidityDateRange | None = None
    price_range: PriceRange | None = None
    included_services: list[str] | None = None
