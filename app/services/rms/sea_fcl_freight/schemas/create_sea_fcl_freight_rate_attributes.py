from datetime import datetime

from pydantic import Field
from utility_app.constants.enums.charge_code_enums import ApplicableUnitTypes

from app.constants.enums.rms_enums import (
    SeaFclFreightRateChargeState,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateServiceRateSourceType,
    SeaFclFreightRateValidityBasis,
)
from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.create_rate_detail import RateDetailRateProof
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateFreeDays,
    SeaFclFreightStorageRateFreeDays,
)


class RequestSeaFclFreightRateServiceCharge(BaseSchema):
    charge_code_id: int
    currency: str | None = None
    unit: ApplicableUnitTypes | None = None
    value: float | None = None
    included_charge_ids: list[int] | None = None
    is_included: bool | None = None
    state: SeaFclFreightRateChargeState | None = None

class RequestSeaFclFreightRateService(BaseSchema):
    id: int
    payment_term: SeaFclFreightRateServicePaymentTerm | None = None
    rate_source_id: int | None = None
    rate_source_type: SeaFclFreightRateServiceRateSourceType | None = None
    charges: list[RequestSeaFclFreightRateServiceCharge] = Field(default_factory=list)


class CreateSeaFclFreightRateAttributesRequest(BaseSchema):
    sea_fcl_freight_rate_id: int
    validity_start_date: datetime
    validity_end_date: datetime
    validity_basis: SeaFclFreightRateValidityBasis
    services: list[RequestSeaFclFreightRateService] | None = None
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None
    origin_storage_free_days: SeaFclFreightStorageRateFreeDays | None = None
    destination_storage_free_days: SeaFclFreightStorageRateFreeDays | None = None
    remarks: str | None = None
    rate_proofs: list[RateDetailRateProof] | None = None
    rate_source_id: str | None = None
    current_tenant_id: int | None = None



class CreateSeaFclFreightRateAttributesResponse(BaseSchema):
    sea_fcl_freight_rate_id: int
    is_conflict: bool = False
    conflicted_rate_id: int | None = None
