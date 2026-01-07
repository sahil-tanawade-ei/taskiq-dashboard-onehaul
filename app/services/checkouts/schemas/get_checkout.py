from datetime import datetime
from typing import Any

from pydantic import Field, model_validator
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import SeaFclFreightRateValidityBasis
from app.core.error_handler import AppValidationError
from app.extensions.base_schema import BaseSchema
from app.services.checkouts.schemas.checkout import CheckoutReadWithOrganization
from app.services.checkouts.schemas.get_sea_fcl_freight_checkout import (
    GetSeaFclFreightCheckoutResponse,
)


class GetCheckoutRequest(BaseSchema):
    reference_id: str
    service_checkout_id: int | None = None


class ResponseSourceDetails(BaseSchema):
    rate_card_id: int = Field(alias="id")
    search_id: int
    requirement_id: int
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None


class GetCheckoutResponse(CheckoutReadWithOrganization):
    organization_user: dict[str, Any]
    service_details: Any | None = None
    source_details: ResponseSourceDetails = Field(default_factory=dict)
    is_expired: bool = False

    @model_validator(mode="after")
    def validate_service_details(self):
        if self.primary_service == ServiceType.SEA_FCL_FREIGHT:
            if not isinstance(self.service_details, GetSeaFclFreightCheckoutResponse):
                raise AppValidationError(
                    details={"service_details": "Must be of type GetSeaFclFreightCheckoutResponse"}
                )

        return self
