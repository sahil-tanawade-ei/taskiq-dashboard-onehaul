from app.constants.enums.rms_enums import RmsDataMatchingResultState
from app.extensions.base_schema import BaseSchema
from typing import Any

class RmsDataMatchingResultRead(BaseSchema):
    id: int
    entity_type: str
    query: str | None = None
    result: dict[str, Any] | None = None
    matching_score: float | None = None
    state: RmsDataMatchingResultState

class RmsDataMatchingResultCreate(BaseSchema):
    entity_type: str
    query: str
    result: dict[str, Any]
    matching_score: float
    state: RmsDataMatchingResultState.MATCHED

