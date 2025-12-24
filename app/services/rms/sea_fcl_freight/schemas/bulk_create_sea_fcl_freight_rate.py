from datetime import datetime

from pydantic import Field
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateServiceApplicableAt,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateServiceRateSourceType,
    SeaFclFreightRateValidityBasis,
    TripType,
)
from app.extensions.base_schema import BaseSchema
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate import (
    CreateSeaFreightRateRequest,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_attributes import (
    RequestSeaFclFreightRateServiceCharge,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateFreeDays,
    SeaFclFreightRateVersionCreate,
)
from app.services.tenant.schemas.tenant_schema import TenantRead


class BulkSeaFclFreightRateService(BaseSchema):
    service_type: ServiceType
    applicability: SeaFclFreightRateServiceApplicableAt
    payment_term: SeaFclFreightRateServicePaymentTerm | None = None
    rate_source_id: int | None = None
    rate_source_type: SeaFclFreightRateServiceRateSourceType | None = None
    charges: list[RequestSeaFclFreightRateServiceCharge] | None  = Field(default_factory=list)
    transportation_leg: int | None = None
    transportation_mode: str | None = None
    sea_fcl_freight_rate_version: SeaFclFreightRateVersionCreate | None = None


class BulkSeaFclFreightRateAttributes(CreateSeaFreightRateRequest):
    rate_detail_id: int | None = None
    validity_start_date: datetime
    validity_end_date: datetime
    validity_basis: SeaFclFreightRateValidityBasis
    services: list[BulkSeaFclFreightRateService] = Field(default_factory=list)
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None
    origin_storage_free_days: dict | None = None
    destination_storage_free_days: dict | None = None
    remarks: str | None = None
    row_uniq_id: str | None = None
    current_tenant: TenantRead
    origin_trip_type_mode1: TripType | None = None
    origin_trip_type_mode2: TripType | None = None
    destination_trip_type_mode1: TripType | None = None
    destination_trip_type_mode2: TripType | None = None




class BulkCreateSeaFclFreightRateRequest(BaseSchema):
    rate_detail_id: int
    sea_fcl_freight_rates: list[BulkSeaFclFreightRateAttributes]


class BulkCreateSeaFclFreightRateResponse(BaseSchema):
    rate_detail_id: int
    csv_row_rate_id_mappings: dict[str, int | None] | None = None
