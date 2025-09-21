from app.constants.enums.rms_enums import RateConflictResourceType, RateConflictConflictType
from app.extensions.base_schema import BaseSchema


class BaseRateConflict(BaseSchema):
    rate_detail_id: int
    resource_id: int
    resource_type: RateConflictResourceType
    conflicted_resource_id: int
    conflict_type: RateConflictConflictType
    resolved: bool
    accepted_resource_id: int | None


class RateConflictCreate(BaseRateConflict):
    pass


class RateConflictRead(BaseRateConflict):
    id: int


class RateConflictResolve(BaseSchema):
    resolved: bool
    accepted_resource_id: int
