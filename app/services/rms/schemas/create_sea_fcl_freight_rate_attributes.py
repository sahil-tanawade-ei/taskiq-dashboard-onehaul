from datetime import datetime

from app.constants.enums.rms_enums import (
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateValidityBasis,
)
from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.sea_fcl_freight_rate_version import SeaFclFreightRateFreeDays


class RequestSeaFclFreightRateServiceCharge(BaseSchema):
    charge_code_id: int
    currency_id: int
    unit: str
    value: int
    included_charge_ids: list[int] | None = None


class RequestSeaFclFreightRateService(BaseSchema):
    id: int
    payment_term: SeaFclFreightRateServicePaymentTerm
    rate_source_id: int | None = None
    rate_source_type: str | None = None
    charges: list[RequestSeaFclFreightRateServiceCharge] | None = None


class CreateSeaFclFreightRateAttributesRequest(BaseSchema):
    sea_fcl_freight_rate_id: int
    validity_start_date: datetime
    validity_end_date: datetime
    validity_basis: SeaFclFreightRateValidityBasis
    services: list[RequestSeaFclFreightRateService] | None = None
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None
    remarks: str | None = None


class CreateSeaFclFreightRateAttributesResponse(BaseSchema):
    sea_fcl_freight_rate_id: int
