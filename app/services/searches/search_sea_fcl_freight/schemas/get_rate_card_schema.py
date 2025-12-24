from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead
from app.services.searches.schemas.search_service_charge_schema import SearchServicesChargeRead
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_routes_schema import (
    SearchSeaFclFreightRoutesSummary,
)


class GetRateCardRequest(BaseSchema):
    rate_card_id: int

class RateCardChargesObject(SearchServicesChargeRead):
    charge_code_data: TenantChargeCodeRead | None = None


class RateCardServiceObject(BaseSchema):
    charges: list[RateCardChargesObject] = []
    is_primary_service: bool = False
    included_in_primary_service: bool = False
    container_size: str | None = None




class GetRateCardResponse(BaseSchema):
    rate_card_id: int
    routes_data: list[SearchSeaFclFreightRoutesSummary] = []
    services_data: dict[str, list[RateCardServiceObject]]
