from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.search_sea_fcl_freight import SearchSeaFclFreightRoutesOrder
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead
from app.services.searches.document_and_admin.schemas.search_document_and_admin_schema import \
    SearchDocumentAndAdminServiceRead
from app.services.searches.haulage_fcl_freight.schemas.search_haulage_fcl_freight_service_schema import \
    SearchHaulageFclFreightServiceRead
from app.services.searches.port_and_terminal.schemas.search_port_and_terminal_service_schema import \
    SearchPortAndTerminalServiceRead
from app.services.searches.schemas.search_service_charge_schema import SearchServicesChargeRead
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_service_repository import \
    SearchSeaFclFreightServiceRepository
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_routes_schema import (
    SearchSeaFclFreightRoutesSummary,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_service_schema import \
    SearchSeaFclFreightServiceRead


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


class RequestGetCheckoutAdditionalServices(BaseSchema):
    haulage_freight_services: list[SearchHaulageFclFreightServiceRead] = []
    port_and_terminal_services: list[SearchPortAndTerminalServiceRead] = []
    document_and_admin_services: list[SearchDocumentAndAdminServiceRead] = []


class GetRateCardResponse(BaseSchema):
    rate_card_id: int
    routes_data: list[SearchSeaFclFreightRoutesSummary] = []
    primary_services: list[SearchSeaFclFreightServiceRead]
    additional_services: RequestGetCheckoutAdditionalServices
