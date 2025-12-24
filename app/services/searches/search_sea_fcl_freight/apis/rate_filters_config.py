from app.services.searches.helper.fetch_week_days import fetch_week_ranges
from app.services.searches.search_sea_fcl_freight.search_sea_fcl_freight_api_router import (
    SearchSeaFclFreightApiRouter,
)

router = SearchSeaFclFreightApiRouter()


@router.get("/sea_fcl_freight_filters_config")
async def sea_fcl_freight_filters_config():
    week_ranges = _fetch_week_ranges()


def _fetch_week_ranges():
    week_ranges = fetch_week_ranges()
    return week_ranges
