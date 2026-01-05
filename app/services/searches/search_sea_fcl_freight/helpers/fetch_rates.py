from app.services.searches.search_sea_fcl_freight.helpers.build_locations_search_blocks import (
    build_route,
)
from app.services.searches.search_sea_fcl_freight.helpers.build_search_plans import (
    build_search_plans,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import (
    SearchSeaFclFreightRequirementRead,
)


def fetch_rates(payload: SearchSeaFclFreightRequirementRead):
    build_route(payload)
    plans = build_search_plans(payload)

    for plan in plans:
        rates = []
        if rates:
            return rates

    return []