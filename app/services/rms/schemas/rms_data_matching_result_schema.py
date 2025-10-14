from app.constants.enums.rms_enums import RmsDataMatchingResultState
from app.extensions.base_schema import BaseSchema
from typing import Any

class RmsDataMatchingResultRead(BaseSchema):
    id: int
    entity_type: str
    query: str | None = None
    result: dict[str, Any] | None = None
    matching_score: float | None = None
    entity_sub_types: list | None = None
    state: str | None = None

class RmsDataMatchingResultCreate(BaseSchema):
    entity_type: str
    query: str
    result: dict[str, Any] | None = None
    matching_score: float | None = None
    entity_sub_types: list | None = None
    state: str  | None = None # Use str instead of Enum
