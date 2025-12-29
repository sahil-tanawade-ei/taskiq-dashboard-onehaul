from typing import Any

from pydantic import model_validator
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout import CheckoutReadWithOrganization

from app.services.checkouts.schemas.get_sea_fcl_freight_checkout import GetSeaFclFreightCheckoutResponse


class GetCheckoutRequest(BaseSchema):
    reference_id: str


class GetCheckoutResponse(CheckoutReadWithOrganization):
    organization_user: dict[str, Any]
    routes: list[dict[str, Any]] = []
    service_type: ServiceType = []
    service_details: Any | None = None

    @model_validator(mode="after")
    def validate_service_details(self):
        if self.primary_service == ServiceType.SEA_FCL_FREIGHT:
            if not isinstance(self.service_details, GetSeaFclFreightCheckoutResponse):
                raise AppValidationError(
                    details={"service_details": "Must be of type GetSeaFclFreightCheckoutResponse"}
                )

        return self
