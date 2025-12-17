from re import A
from app.constants.enums.margin_enums import (
    MarginSlabMarginType,
    MarginSlabState,
    MarginSlabType,
    MarginSlabUnit,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_schema import BaseSchema


class BaseMarginSlab(BaseSchema):
    slab_type: MarginSlabType
    slab_unit: MarginSlabUnit | None = None
    slab_lower_limit: float | None = None
    slab_upper_limit: float | None = None
    margin_type: MarginSlabMarginType
    margin_value: float
    margin_min_value: float | None = None
    margin_max_value: float | None = None
    tenant_currency: str
    tenant_currency_id: int
    state: MarginSlabState = MarginSlabState.ACTIVE
    slab_level: int


class BaseMarginSlabRequest(BaseSchema):
    slab_unit: MarginSlabUnit | None = None
    slab_lower_limit: float | None = None
    slab_upper_limit: float | None = None
    margin_value: float
    margin_min_value: float | None = None
    margin_max_value: float | None = None
    tenant_currency: str
    tenant_currency_id: int
    slab_level: int


class CreateMarginSlabRequest(BaseMarginSlabRequest):
    pass


class UpdateMarginSlabRequest(BaseMarginSlabRequest):
    pass


class MarginSlabCreate(BaseMarginSlab):
    margin_attribute_id: int | None = None


class MarginSlabRead(BaseSchema):
    id: int
    state: MarginSlabState
    slab_type: MarginSlabType
    slab_unit: MarginSlabUnit | None = None
    slab_lower_limit: float | None = None
    slab_upper_limit: float | None = None
    margin_type: MarginSlabMarginType
    margin_value: float | None = None
    margin_min_value: float | None = None
    margin_max_value: float | None = None
    tenant_currency: str
    tenant_currency_id: int
    tenant_currency_detail: dict | None = None
    slab_level: int | None = None
