from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutRouteServiceScope, CheckoutRouteState
from app.extensions.base_schema import BaseSchema
from app.services.locations.schemas.tenant_location import TenantLocationReadSummary


class BaseCheckoutRoute(BaseSchema):
    checkout_id: int
    origin_location_id: int
    destination_location_id: int | None = None
    service_scope: CheckoutRouteServiceScope
    service_id: int
    service_type: ServiceType
    primary_service_id: int | None = None
    primary_service_type: ServiceType | None = None
    sequence: int = 0


class CheckoutRouteCreate(BaseCheckoutRoute):
    state: CheckoutRouteState = CheckoutRouteState.ACTIVE


class CheckoutRouteRead(BaseCheckoutRoute):
    id: int
    state: CheckoutRouteState
