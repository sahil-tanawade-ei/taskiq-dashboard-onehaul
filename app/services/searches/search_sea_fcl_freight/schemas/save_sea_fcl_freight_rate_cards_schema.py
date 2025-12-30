from app.constants.enums.margin_enums import ServiceType
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.rms.sea_fcl_freight.schemas.search_sea_fcl_freight_rates_schema import (
    SearchSeaFclFreightRatesResponse,
)
from app.services.searches.schemas.search_service_charge_schema import SearchServicesChargeRead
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


class ServiceChargesMappings(BaseSchema):
    service_id: int
    service_type: ServiceType
    is_primary_service: bool | None = False
    charges: list[SearchServicesChargeRead] | None = []
