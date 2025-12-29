from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.search_sea_fcl_freight import SearchSeaFclFreightRoutesOrder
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
    container_size: str | None = None



class RateCardServiceObject(BaseSchema):
    charges: list[RateCardChargesObject] = []
    is_primary_service: bool = False
    included_in_primary_service: bool = False
    container_size: str | None = None
    service_name: str


class ServicesObject(BaseSchema):
    services: list[RateCardServiceObject] | None = None
    total_amount: int | None = None
    total_amount_currency: int | None = None


class GetRateCardResponse(BaseSchema):
    rate_card_id: int
    routes_data: list[SearchSeaFclFreightRoutesSummary] = []
    services_data: dict
