from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_schema import BaseSchema


class CreateRateServiceAndChargesRequest(BaseSchema):
    rates: list
    primary_service: ServiceType
