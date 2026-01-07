from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutDocumentAndAdminServiceState
from app.constants.enums.rms_enums import SeaFclFreightRateServiceApplicableAt
from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_service_charge import (
    CheckoutServiceChargeReadWithChargeDetail,
)


class BaseCheckoutDocumentAndAdminService(BaseSchema):
    checkout_id: int
    location_id: int
    container_type: str
    container_count: int
    container_size: str
    operator_id: int
    service_provider_id: int
    is_primary: bool = False
    primary_service_type: ServiceType | None = None
    primary_service_id: int | None = None
    applicability: SeaFclFreightRateServiceApplicableAt | None = None
    included_in_primary_service: bool = False


class CheckoutDocumentAndAdminServiceCreate(BaseCheckoutDocumentAndAdminService):
    state: CheckoutDocumentAndAdminServiceState = CheckoutDocumentAndAdminServiceState.ACTIVE


class CheckoutDocumentAndAdminServiceRead(BaseCheckoutDocumentAndAdminService):
    id: int
    state: CheckoutDocumentAndAdminServiceState


class CheckoutDocumentAndAdminServiceWithChargesRead(CheckoutDocumentAndAdminServiceRead):
    included_in_primary_service: bool = False
    applicability: SeaFclFreightRateServiceApplicableAt | None = None
    charges: list[CheckoutServiceChargeReadWithChargeDetail] = []
