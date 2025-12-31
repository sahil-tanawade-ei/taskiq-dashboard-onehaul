import enum

from pydantic import field_validator

from app.extensions.base_schema import BaseSchema


class CheckoutApplyTo(enum.Enum):
    ALL_LINE_ITEMS_OF_A_SERVICE = "all_line_items_of_a_service"
    SPECIFIC_LINE_ITEMS = "specific_line_items"
    ALL_LINE_ITEMS = "all_line_items"


class CheckoutDistributionStrategy(enum.Enum):
    LINE_ITEMS_EQUAL = "line_items_equal"
    LINE_ITEMS_WEIGHTED = "line_items_weighted"
    LINE_ITEMS_FIXED = "line_items_fixed"


class CheckoutMarginBehavior(enum.Enum):
    ADD_TO_EXISTING_MARGIN = "add_to_existing_margin"
    REPLACE_EXISTING_MARGIN = "replace_existing_margin"
    SKIP_LINE_ITEM = "skip_line_item"


class CheckoutSeaFclFreightMargin(BaseSchema):
    margin_apply_to: CheckoutApplyTo
    primary_service_ids: list[int] | None = []
    distribution_strategy: CheckoutDistributionStrategy
    margin_behavior: CheckoutMarginBehavior
    currency: str
    margin_value: float = 0.0

    @field_validator("currency", mode="before")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return value.upper()


class UpdateCheckoutMarginRequest(BaseSchema):
    reference_id: str
    sea_fcl_freight_margin: CheckoutSeaFclFreightMargin | None = None


class UpdateCheckoutMarginResponse(BaseSchema):
    reference_id: str
