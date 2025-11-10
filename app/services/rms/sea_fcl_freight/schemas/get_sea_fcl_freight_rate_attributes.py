from datetime import datetime

from app.constants.enums.rms_enums import SeaFclFreightRateState, SeaFclFreightRateValidityBasis
from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.rate_detail import RateDetailSummary
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceReadSummaryWithChargesSummary,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateFreeDays,
    SeaFclFreightStorageRateFreeDays,
)


class GetSeaFclFreightRateAttributesRequest(BaseSchema):
    sea_fcl_freight_rate_id: int


class GetSeaFclFreightRateAttributesResponse(BaseSchema):
    sea_fcl_freight_rate_id: int
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    services: list[SeaFclFreightRateServiceReadSummaryWithChargesSummary]
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None
    origin_storage_free_days: SeaFclFreightStorageRateFreeDays | None = None
    destination_storage_free_days: SeaFclFreightStorageRateFreeDays | None = None
    remarks: str | None = None
    state: SeaFclFreightRateState | None = None
    rate_detail: RateDetailSummary | None = None
    rate_source_id: str | None = None

