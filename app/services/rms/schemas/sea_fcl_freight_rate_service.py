from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateServiceApplicableAt,
    SeaFclFreightRateServicePaymentTerm,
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


class SeaFclFreightRateServiceCreate(BaseSeaFclFreightRateService):
    state: SeaFclFreightRateServiceState = SeaFclFreightRateServiceState.ACTIVE


class SeaFclFreightRateServiceRead(BaseSeaFclFreightRateService):
    id: int
    state: SeaFclFreightRateServiceState
