from datetime import datetime

from app.constants.enums.rms_enums import (
    SeaFclFreightRateValidityBasis,
    SeaFclFreightRateVersionState,
)
from app.extensions.base_schema import BaseSchema
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateFreeDays,
    SeaFclFreightStorageRateFreeDays,
)


class CreateSeaFclFreightRateVersionRequest(BaseSchema):
    sea_fcl_freight_rate_id: int
    version: float = 0.1
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    origin_free_days: SeaFclFreightRateFreeDays | None = None
    destination_free_days: SeaFclFreightRateFreeDays | None = None
    origin_storage_free_days: SeaFclFreightStorageRateFreeDays | None = None
    destination_storage_free_days: SeaFclFreightStorageRateFreeDays | None = None
    state: SeaFclFreightRateVersionState = SeaFclFreightRateVersionState.ACTIVE
    remarks: str | None = None


class CreateSeaFclFreightRateVersionResponse(BaseSchema):
    id: int
    sea_fcl_freight_rate_id: int
    version_number: float
