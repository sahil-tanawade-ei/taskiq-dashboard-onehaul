from datetime import datetime

from pydantic import computed_field
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateServiceApplicableAt,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateServices,
    SeaFclFreightRateValidityBasis,
)
from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.sea_fcl_freight_rate_version import SeaFclFreightRateFreeDays


class GetSeaFclFreightRateAttributesRequest(BaseSchema):
    sea_fcl_freight_rate_id: int


class ResponseSeaFclFreightRateServiceCharge(BaseSchema):
    id: int
    charge_code: str
    charge_code_id: int
    currency_id: int
    unit: str
    value: int
    included_charge_ids: list[int] | None = None


class ResponseSeaFclFreightRateService(BaseSchema):
    id: int
    payment_term: SeaFclFreightRateServicePaymentTerm | None = None
    service_type: ServiceType
    applicable_at: SeaFclFreightRateServiceApplicableAt
    rate_source_type: str | None = None
    rate_source_id: int | None = None
    charges: list[ResponseSeaFclFreightRateServiceCharge] | None = None

    @computed_field
    @property
    def service_name(self) -> str:
        if self.service_type == ServiceType.SEA_FCL_FREIGHT.value:
            return SeaFclFreightRateServices.SEA_FCL_FREIGHT.value
        else:
            return f"{self.applicable_at}_{self.service_type}"


class GetSeaFclFreightRateAttributesResponse(BaseSchema):
    sea_fcl_freight_rate_id: int
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    services: list[ResponseSeaFclFreightRateService] | None = None
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None
    remarks: str | None = None
