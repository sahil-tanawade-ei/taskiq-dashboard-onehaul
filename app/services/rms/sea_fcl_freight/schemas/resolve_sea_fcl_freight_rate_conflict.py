from app.extensions.base_schema import BaseSchema


class ResolveSeaFclFreightRateConflictRequest(BaseSchema):
    rate_detail_id: int


class ResolveSeaFclFreightRateConflictResponse(BaseSchema):
    message: str = "Conflict resolved successfully"
