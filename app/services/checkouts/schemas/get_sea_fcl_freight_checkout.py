from datetime import date

from pydantic import Field
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_document_and_admin_service import (
    CheckoutDocumentAndAdminServiceWithChargesRead,
)
from app.services.checkouts.schemas.checkout_haulage_fcl_freight_service import (
    CheckoutHaulageFclFreightServiceWithChargesRead,
)
from app.services.checkouts.schemas.checkout_port_and_terminal_service import (
    CheckoutPortAndTerminalServiceWithChargesRead,
)
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service import (
    CheckoutSeaFclFreightServiceWithChargesRead,
)
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service_commodity import (
    CheckoutSeaFclFreightServiceCommodityRead,
)
from app.services.checkouts.schemas.sea_fcl_freight_checkout import SeaFclFreightCheckoutRead
from app.services.commodities.schemas.tenant_commodities import TenantCommodityReadSummary
from app.services.locations.schemas.tenant_location import TenantLocationReadSummary
from app.services.operators.schemas.tenant_operator import TenantOperatorReadSummary


class GetSeaFclFreightCheckoutRequest(BaseSchema):
    checkout_id: int
    service_checkout_id: int | None = None
    currency: str = "USD"


class ResponseContainer(BaseSchema):
    container_type: str
    container_size: str
    container_count: int


class RequestGetCheckoutAdditionalServices(BaseSchema):
    haulage_fcl_freight: list[CheckoutHaulageFclFreightServiceWithChargesRead] = []
    port_and_terminal: list[CheckoutPortAndTerminalServiceWithChargesRead] = []
    document_and_admin: list[CheckoutDocumentAndAdminServiceWithChargesRead] = []


class ResponseCheckoutRouteDetails(BaseSchema):
    origin_location: TenantLocationReadSummary
    destination_location: TenantLocationReadSummary | None = None
    service_type: ServiceType
    origin_services: list[ServiceType] = []
    destination_services: list[ServiceType] = []
    applicability: ChargeCodeApplicability | None = None


class GetSeaFclFreightCheckoutResponse(BaseSchema):
    origin_port: TenantLocationReadSummary
    destination_port: TenantLocationReadSummary
    commodity: TenantCommodityReadSummary
    operator: TenantOperatorReadSummary
    containers: list[ResponseContainer]
    routes: list[ResponseCheckoutRouteDetails] = Field(default_factory=list)
    primary_services: list[CheckoutSeaFclFreightServiceWithChargesRead]
    additional_services: RequestGetCheckoutAdditionalServices
    cargo_weight: float = 0.0
    movement_type: SeaFclFreightRateMovementType | None = None
    preferred_sailing_date: date | None = None
    remarks: str | None = None
    container_commodity_mappings: list[CheckoutSeaFclFreightServiceCommodityRead] = Field(default_factory=list)
    is_bookable: bool = True
    latest_sea_fcl_freight_checkout_id: int | None = None
    latest_sea_fcl_freight_checkout: SeaFclFreightCheckoutRead | None = None
