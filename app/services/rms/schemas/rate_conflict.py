from app.constants.enums.rms_enums import RateConflictConflictType, RateConflictResourceType
from app.extensions.base_schema import BaseSchema


class BaseRateConflict(BaseSchema):
    rate_detail_id: int
    resource_id: int
    resource_type: RateConflictResourceType
    conflicted_resource_id: int
    conflict_type: RateConflictConflictType
    resolved: bool = False
    accepted_resource_id: int | None = None


class RateConflictCreate(BaseRateConflict):
    pass


class RateConflictRead(BaseRateConflict):
    id: int


class RateConflictResolve(BaseSchema):
    resolved: bool
    accepted_resource_id: int
