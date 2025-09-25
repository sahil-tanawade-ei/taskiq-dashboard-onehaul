from app.constants.enums.rms_enums import RateConflictConflictType
from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.rate_conflict import RateConflictCreate


class CreateRateConflictRequest(RateConflictCreate):
    pass


class CreateRateConflictResponse(BaseSchema):
    id: int
    conflict_type: RateConflictConflictType
    conflicted_resource_id: int
