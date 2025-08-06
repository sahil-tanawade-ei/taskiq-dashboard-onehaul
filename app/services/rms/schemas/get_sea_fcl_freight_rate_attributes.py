from datetime import datetime

from app.constants.enums.rms_enums import SeaFclFreightRateValidityBasis
from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceReadSummary,
)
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


class ResponseSeaFclFreightRateService(SeaFclFreightRateServiceReadSummary):
    charges: list[ResponseSeaFclFreightRateServiceCharge] | None = None


class GetSeaFclFreightRateAttributesResponse(BaseSchema):
    sea_fcl_freight_rate_id: int
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    services: list[ResponseSeaFclFreightRateService] | None = None
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None
    remarks: str | None = None
