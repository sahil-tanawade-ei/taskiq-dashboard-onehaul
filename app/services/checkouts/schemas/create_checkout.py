from pydantic import Field

from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout import CheckoutCreate
from app.services.checkouts.schemas.checkout_document_and_admin_service import CheckoutDocumentAndAdminServiceCreate
from app.services.checkouts.schemas.checkout_haulage_fcl_freight_service import CheckoutHaulageFclFreightServiceCreate
from app.services.checkouts.schemas.checkout_port_and_terminal_service import CheckoutPortAndTerminalServiceCreate
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service import CheckoutSeaFclFreightServiceCreate


class CheckoutSeaFclFreightAttribute(CheckoutSeaFclFreightServiceCreate):
    checkout_id: int | None = Field(default=None, exclude=True)


class CheckoutHaulageFclFreightAttribute(CheckoutHaulageFclFreightServiceCreate):
    checkout_id: int | None = Field(default=None, exclude=True)
    primary_service_id: int


class CheckoutDocumentAndAdminServiceAttribute(CheckoutDocumentAndAdminServiceCreate):
    checkout_id: int | None = Field(default=None, exclude=True)
    primary_service_id: int


class CheckoutPortAndTerminalServiceAttribute(CheckoutPortAndTerminalServiceCreate):
    checkout_id: int | None = Field(default=None, exclude=True)
    primary_service_id: int


class CreateCheckoutRequest(CheckoutCreate):
    sea_fcl_freight_services: list[CheckoutSeaFclFreightAttribute] = Field(default_factory=list)
    haulage_fcl_freight_services: list[CheckoutHaulageFclFreightAttribute] = Field(default_factory=list)
    document_and_admin_services: list[CheckoutDocumentAndAdminServiceAttribute] = Field(default_factory=list)
    port_and_terminal_services: list[CheckoutPortAndTerminalServiceAttribute] = Field(default_factory=list)


class CreateCheckoutResponse(BaseSchema):
    checkout_id: int
