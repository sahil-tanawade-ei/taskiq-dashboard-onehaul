from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_document_and_admin_service import CheckoutDocumentAndAdminServiceRead, \
    CheckoutDocumentAndAdminServiceWithChargesRead
from app.services.checkouts.schemas.checkout_haulage_fcl_freight_service import \
    CheckoutHaulageFclFreightServiceWithChargesRead
from app.services.checkouts.schemas.checkout_port_and_terminal_service import CheckoutPortAndTerminalServiceRead, \
    CheckoutPortAndTerminalServiceWithChargesRead
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service import CheckoutSeaFclFreightServiceWithChargesRead
from app.services.commodities.schemas.tenant_commodities import TenantCommodityReadSummary
from app.services.locations.schemas.tenant_location import TenantLocationReadSummary
from app.services.operators.schemas.tenant_operator import TenantOperatorReadSummary


class GetSeaFclFreightCheckoutRequest(BaseSchema):
    checkout_id: int


class ResponseContainer(BaseSchema):
    container_type: str
    container_size: str
    container_count: int


class RequestGetCheckoutAdditionalServices(BaseSchema):
    haulage_freight_services: list[CheckoutHaulageFclFreightServiceWithChargesRead] = []
    port_and_terminal_services: list[CheckoutPortAndTerminalServiceWithChargesRead] = []
    document_and_admin_services: list[CheckoutDocumentAndAdminServiceWithChargesRead] = []


class GetSeaFclFreightCheckoutResponse(BaseSchema):
    origin_port: TenantLocationReadSummary
    destination_port: TenantLocationReadSummary
    commodity: TenantCommodityReadSummary
    operator: TenantOperatorReadSummary
    containers: list[ResponseContainer]
    primary_services: list[CheckoutSeaFclFreightServiceWithChargesRead]
    additional_services: RequestGetCheckoutAdditionalServices
    cargo_weight: float = 0.0
    movement_type: SeaFclFreightRateMovementType | None = None
