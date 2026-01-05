from datetime import datetime

from app.extensions.base_schema import BaseSchema
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate import SeaFclFreightRateRead
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceReadSummaryWithChargesSummary,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersionRead,
)


class SearchSeaFclFreightRatesFilters(BaseSchema):
    commodity_id: int
    container_id: int | list[int] | None = None
    tenant_entity_id: int | None = None
    validity_start: datetime | None = None



class SearchSeaFclFreightRatesDtoSchema(BaseSchema):
    filters: SearchSeaFclFreightRatesFilters
    plan: dict


class SearchSeaFclFreightRatesResponse(SeaFclFreightRateRead):
    services: list[SeaFclFreightRateServiceReadSummaryWithChargesSummary] | None = None
    version_data: SeaFclFreightRateVersionRead | None = None
    service_provider_id: int | None = None
    rate_merging_key: str | None = None
    owning_entity_id: int | None = None
    procuring_entity_id: int | None = None


class SearchSeaFclFreightRateResponseDto(BaseSchema):
    rates: list[SearchSeaFclFreightRatesResponse] | None = None
