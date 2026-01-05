from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_schema import BaseSchema
from app.services.rms.sea_fcl_freight.schemas.search_sea_fcl_freight_rates_schema import (
    SearchSeaFclFreightRatesResponse,
)
from app.services.searches.schemas.search_service_charge_schema import SearchServicesChargeRead, \
    SearchServicesChargeTemp
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import (
    SearchSeaFclFreightRequirementRead,
)


class SearchRoutesPlans(BaseSchema):
    routes_plans: list
    applied_routes_plans: dict


class SaveSeaFclFreightRateCardsRequest(BaseSchema):
    rates: dict[str, list[SearchSeaFclFreightRatesResponse]]
    requirement: SearchSeaFclFreightRequirementRead
    search_routes_plans: SearchRoutesPlans


class ServiceChargesMappings(BaseSchema):
    service_type: ServiceType
    is_primary_service: bool | None = False
    charges: list[SearchServicesChargeTemp] | None = []
    container_size: str | None = None
    total_amount: float | None = None
    total_amount_currency: str | None = None
    all_services_total_amount: float | None = None
    all_services_total_amount_currency: str | None = None
    rate_service_id: int
    rate_primary_service_id: int | None = None
    search_service_id: int | None = None
    service_dto: dict

