from app.extensions.base_schema import BaseSchema


class ResolveSeaFclFreightRateConflictRequest(BaseSchema):
    sea_fcl_freight_rate_id: int
    conflicted_rate_id: int
    accepted_rate_id: int


class ResolveSeaFclFreightRateConflictResponse(BaseSchema):
    message: str = "Conflict resolved successfully"
