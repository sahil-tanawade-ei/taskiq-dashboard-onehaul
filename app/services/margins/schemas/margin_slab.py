from app.constants.enums.margin_enums import (
    MarginSlabMarginType,
    MarginSlabState,
    MarginSlabType,
    MarginSlabUnit,
)
from app.extensions.base_schema import BaseSchema


class BaseMarginSlab(BaseSchema):
    slab_type: MarginSlabType
    slab_unit: MarginSlabUnit | None = None
    slab_lower_limit: int | None = None
    slab_upper_limit: int | None = None
    margin_type: MarginSlabMarginType
    margin_value: float | None = None
    margin_min_value: float | None = None
    margin_max_value: float | None = None
    currency: str | None = None
    state: MarginSlabState = MarginSlabState.ACTIVE


class MarginSlabCreate(BaseMarginSlab):
    margin_attribute_id: int | None = None


class MarginSlabUpdate(BaseSchema):
    id: int
    margin_attribute_id: int | None = None
    slab_type: MarginSlabType | None = None
    slab_unit: MarginSlabUnit | None = None
    slab_lower_limit: int | None = None
    slab_upper_limit: int | None = None
    margin_type: MarginSlabMarginType | None = None
    margin_value: float | None = None
    margin_min_value: float | None = None
    margin_max_value: float | None = None
    currency: str | None = None
    state: MarginSlabState | None = None


class MarginSlabRead(BaseMarginSlab):
    id: int
    state: MarginSlabState

