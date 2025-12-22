from app.constants.enums.checkout_enums import CheckoutDocumentAndAdminServiceState
from app.extensions.base_schema import BaseSchema


class BaseCheckoutDocumentAndAdminService(BaseSchema):
    checkout_id: int
    location_id: int
    operator_id: int
    service_provider_id: int
    is_primary: bool = False


class CheckoutDocumentAndAdminServiceCreate(BaseCheckoutDocumentAndAdminService):
    state: CheckoutDocumentAndAdminServiceState = CheckoutDocumentAndAdminServiceState.ACTIVE


class CheckoutDocumentAndAdminServiceRead(BaseCheckoutDocumentAndAdminService):
    id: int
    state: CheckoutDocumentAndAdminServiceState
