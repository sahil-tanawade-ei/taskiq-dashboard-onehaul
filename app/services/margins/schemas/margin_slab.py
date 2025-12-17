from re import A, S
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
    slab_lower_limit: int | None = None
    slab_upper_limit: int | None = None
    margin_type: MarginSlabMarginType
    margin_value: float
    margin_min_value: float | None = None
    margin_max_value: float | None = None
    margin_currency: str
    margin_currency_id: int
    state: MarginSlabState = MarginSlabState.ACTIVE
    slab_level: int
    slab_currency: str
    slab_currency_id: int


class BaseMarginSlabRequest(BaseSchema):
    slab_unit: MarginSlabUnit | None = None
    slab_lower_limit: int | None = None
    slab_upper_limit: int | None = None
    margin_value: float
    margin_min_value: float | None = None
    margin_max_value: float | None = None
    margin_currency: str
    margin_currency_id: int
    slab_level: int
    # slab_currency: str
    # slab_currency_id: int


class CreateMarginSlabRequest(BaseMarginSlabRequest):
    pass


class UpdateMarginSlabRequest(BaseMarginSlabRequest):
    pass


class MarginSlabCreate(BaseMarginSlab):
    margin_attribute_id: int | None = None


class CurrencyDetails(BaseSchema):
    id: int
    name: str
    alphabetic_code: str
    numeric_code: str
    symbol: str
    fractional_unit: str
    entity_flag: str


class MarginSlabRead(BaseSchema):
    id: int
    state: MarginSlabState
    slab_type: MarginSlabType
    slab_unit: MarginSlabUnit | None = None
    slab_lower_limit: int | None = None
    slab_upper_limit: int | None = None
    margin_type: MarginSlabMarginType
    margin_value: float | None = None
    margin_min_value: float | None = None
    margin_max_value: float | None = None
    margin_currency: str
    margin_currency_id: int
    margin_currency_detail: CurrencyDetails | None = None
    slab_level: int | None = None
    slab_currency: str
    slab_currency_id: int
    slab_currency_detail: CurrencyDetails | None = None
