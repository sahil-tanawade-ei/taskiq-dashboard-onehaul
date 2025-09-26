from app.extensions.base_schema import BaseSchema


class CheckSeaFclFreightRateConflictRequest(BaseSchema):
    sea_fcl_freight_rate_id: int

class CheckSeaFclFreightRateConflictResponse(BaseSchema):
    is_conflict: bool