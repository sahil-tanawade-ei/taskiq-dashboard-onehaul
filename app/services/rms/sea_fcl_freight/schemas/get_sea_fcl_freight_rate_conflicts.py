from app.constants.enums.rms_enums import RateConflictConflictType
from app.extensions.base_schema import BaseSchema
from app.services.rms.sea_fcl_freight.schemas.list_sea_fcl_freight_rates import (
    ListSeaFclFreightRateRead,
)


class GetSeaFclFreightRateConflictRequest(BaseSchema):
    rate_detail_id: int
    page: int = 1
    page_limit: int = 5


class GetSeaFclFreightRateConflictDto(BaseSchema):
    id: int
    conflict_type: RateConflictConflictType
    existing_rate: ListSeaFclFreightRateRead
    conflicted_rate: ListSeaFclFreightRateRead


class GetSeaFclFreightRateConflictResponse(BaseSchema):
    data: list[GetSeaFclFreightRateConflictDto]
    total_count: int
    page: int
    page_limit: int
