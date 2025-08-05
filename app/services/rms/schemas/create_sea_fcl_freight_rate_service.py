from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import SeaFclFreightRateServiceState
from app.extensions.base_schema import BaseSchema
from app.services.rms.models.sea_fcl_freight_rate_service import SeaFclFreightRateService
from app.services.rms.schemas.sea_fcl_freight_rate_service import SeaFclFreightRateServiceCreate


class CreateSeaFclFreightRateServiceRequest(SeaFclFreightRateServiceCreate):
    pass


class CreateSeaFclFreightRatesServiceResponse(BaseSchema):
    id: int
    state: SeaFclFreightRateServiceState
    service_type: ServiceType
