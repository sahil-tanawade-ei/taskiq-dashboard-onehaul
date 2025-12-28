from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout_document_and_admin_service import CheckoutDocumentAndAdminServiceCreate
from app.services.checkouts.schemas.create_checkout_service_charge import CreateCheckoutServiceChargeRequest


class CreateCheckoutDocumentAndAdminServiceRequest(CheckoutDocumentAndAdminServiceCreate):
    charges: list[CreateCheckoutServiceChargeRequest] = []

class CreateCheckoutDocumentAndAdminServiceResponse(BaseSchema):
    checkout_document_and_admin_service_id: int