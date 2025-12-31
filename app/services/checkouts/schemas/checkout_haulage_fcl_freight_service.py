from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutHaulageFclFreightServiceState
from app.constants.enums.rms_enums import SeaFclFreightRateServiceApplicableAt, SeaFclFreightRateTransportationMode
from app.extensions.base_schema import BaseSchema
from app.services.checkouts.models.checkout_haulage_fcl_freight_service import CheckoutHaulageFclFreightService
from app.services.checkouts.schemas.checkout_service_charge import CheckoutServiceChargeRead, \
    CheckoutServiceChargeReadWithChargeDetail


class BaseCheckoutHaulageFclFreightService(BaseSchema):
    checkout_id: int
    origin_location_id: int
    destination_location_id: int
    container_type: str
    container_count: int
    container_size: str
    operator_id: int
    service_provider_id: int
    is_primary: bool = False
    primary_service_type: ServiceType | None = None
    primary_service_id: int | None = None
    applicability: SeaFclFreightRateServiceApplicableAt | None = None
    trip_type: str | None = None
    transportation_mode: SeaFclFreightRateTransportationMode | None = None
    transportation_leg: int | None = None


class CheckoutHaulageFclFreightServiceCreate(BaseCheckoutHaulageFclFreightService):
    state: CheckoutHaulageFclFreightServiceState = CheckoutHaulageFclFreightServiceState.ACTIVE


class CheckoutHaulageFclFreightServiceRead(BaseCheckoutHaulageFclFreightService):
    id: int
    state: CheckoutHaulageFclFreightServiceState
    transportation_leg: int = 1


class CheckoutHaulageFclFreightServiceWithChargesRead(CheckoutHaulageFclFreightServiceRead):
    applicability: SeaFclFreightRateServiceApplicableAt | None = None
    charges: list[CheckoutServiceChargeReadWithChargeDetail] = []
