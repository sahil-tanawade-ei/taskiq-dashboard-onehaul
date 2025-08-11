from datetime import datetime

from app.extensions.base_schema import BaseSchema


class DuplicateSeaFclFreightRateRequest(BaseSchema):
    sea_fcl_freight_rate_id: int
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None


class DuplicateSeaFclFreightRateResponse(BaseSchema):
    new_sea_fcl_freight_rate_id: int
