from pydantic import computed_field
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateServiceApplicableAt,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateServices,
    SeaFclFreightRateServiceState,
)
from app.extensions.base_schema import BaseSchema


class BaseSeaFclFreightRateService(BaseSchema):
    sea_fcl_freight_rate_id: int
    sea_fcl_freight_rate_version_id: int
    service_type: ServiceType
    applicable_at: SeaFclFreightRateServiceApplicableAt
    payment_term: SeaFclFreightRateServicePaymentTerm | None = None
    rate_source_type: str | None = None
    rate_source_id: int | None = None


class SeaFclFreightRateServiceCreate(BaseSeaFclFreightRateService):
    state: SeaFclFreightRateServiceState = SeaFclFreightRateServiceState.ACTIVE


class SeaFclFreightRateServiceRead(BaseSeaFclFreightRateService):
    id: int
    state: SeaFclFreightRateServiceState


class SeaFclFreightRateServiceReadSummary(BaseSchema):
    id: int
    service_type: ServiceType
    applicable_at: SeaFclFreightRateServiceApplicableAt
    payment_term: SeaFclFreightRateServicePaymentTerm | None = None
    rate_source_type: str | None = None

    @computed_field
    @property
    def service_name(self) -> str:
        if self.service_type == ServiceType.SEA_FCL_FREIGHT.value:
            return SeaFclFreightRateServices.SEA_FCL_FREIGHT.value
        else:
            return f"{self.applicable_at}_{self.service_type}"


class SeaFclFreightRateServiceUpdate(BaseSchema):
    id: int
    payment_term: SeaFclFreightRateServicePaymentTerm | None = None
    rate_source_type: str | None = None
    rate_source_id: int | None = None
