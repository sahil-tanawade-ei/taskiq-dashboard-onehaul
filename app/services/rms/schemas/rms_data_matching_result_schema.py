from typing import Any

from app.extensions.base_schema import BaseSchema


class RmsDataMatchingResultRead(BaseSchema):
    id: int
    entity_type: str
    query: str | None = None
    result: dict[str, Any] | None = None
    matching_score: float | None = None
    entity_sub_type: str | None = None
    state: str | None = None

class RmsDataMatchingResultCreate(BaseSchema):
    entity_type: str
    query: str
    result: dict[str, Any] | None = None
    matching_score: float | None = None
    entity_sub_type: str | None = None
    state: str  | None = None # Use str instead of Enum
