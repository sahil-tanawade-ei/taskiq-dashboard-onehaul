from app.extensions.base_schema import BaseSchema
from app.services.rms.sea_fcl_freight.schemas.search_sea_fcl_freight_rates_schema import (
    SearchSeaFclFreightRatesResponse,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import (
    SearchSeaFclFreightRequirementRead,
)


class SearchRoutesPlans(BaseSchema):
    routes_plans: list
    applied_routes_plans: dict


class SaveSeaFclFreightRateCardsRequest(BaseSchema):
    rates: list[SearchSeaFclFreightRatesResponse]
    requirement: SearchSeaFclFreightRequirementRead
    search_routes_plans: SearchRoutesPlans
