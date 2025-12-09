from re import A
from app.constants.enums.margin_enums import (
    MarginSlabMarginType,
    MarginSlabState,
    MarginSlabType,
    MarginSlabUnit,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_schema import BaseSchema
from pydantic import model_validator


class BaseMarginSlab(BaseSchema):
    slab_type: MarginSlabType
    slab_unit: MarginSlabUnit | None = None
    slab_lower_limit: int | None = None
    slab_upper_limit: int | None = None
    margin_type: MarginSlabMarginType
    margin_value: float | None = None
    margin_min_value: float | None = None
    margin_max_value: float | None = None
    tenant_currency: str
    tenant_currency_id: int
    state: MarginSlabState = MarginSlabState.ACTIVE


class MarginSlabCreate(BaseMarginSlab):
    margin_attribute_id: int | None = None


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
    tenant_currency: str
    tenant_currency_id: int
    tenant_currency_detail: dict | None = None


class ValidateSlabsDataTiered(BaseSchema):
    slabs_data: list[MarginSlabCreate]

    @model_validator(mode="after")
    def validate_slabs_data_tiered(self):
        slabs_data = self.slabs_data

        for slab_row, slab_data in enumerate(slabs_data):
            # Validate that all tiered slabs have lower_limit
            if slab_data.slab_lower_limit is None:
                raise AppValidationError(
                    f"Slab lower limit is required for tiered margin slabs. "
                    f"Slab {slab_row + 1} is missing lower_limit."
                )

            # Validate that lower_limit is greater than 0
            if slab_data.slab_lower_limit <= 0:
                raise AppValidationError(
                    f"Slab lower limit ({slab_data.slab_lower_limit}) must be greater than 0 for slab {slab_row + 1}."
                )

            # Validate that lower_limit is equal to 1 for 1st slab
            if slab_row == 0:
                if slab_data.slab_lower_limit != 1:
                    raise AppValidationError(
                        f"Slab {slab_row + 1} lower_limit must be equal to 1"
                    )

            if slab_row < len(slabs_data) - 1:
                # Validate that upper_limit is not null for non-last slabs
                if slab_data.slab_upper_limit is None:
                        raise AppValidationError(
                        f"Only the last slab can have upper_limit as null (infinity). "
                        f"Slab {slab_row + 1} has upper_limit as null but is not the last slab."
                    )

                # Validate that upper_limit is greater than 0
                if slab_data.slab_upper_limit <= 0:
                    raise AppValidationError(
                        f"Slab upper_limit ({slab_data.slab_upper_limit}) must be greater than 0 for slab {slab_row + 1} ."
                    )

            # Validate upper_limit > lower_limit (when upper_limit is not null)
            if slab_data.slab_upper_limit is not None and slab_data.slab_upper_limit <= slab_data.slab_lower_limit:
                raise AppValidationError(
                    f"Slab upper_limit ({slab_data.slab_upper_limit}) must be greater than "
                    f"lower_limit ({slab_data.slab_lower_limit}) for slab {slab_row + 1}."
                )

            # Validate ordering: next slab's lower_limit > previous slab's upper_limit
            if slab_row > 0:
                prev_slab = slabs_data[slab_row - 1]

                if slab_data.slab_lower_limit <= prev_slab.slab_upper_limit:
                    raise AppValidationError(
                        f"Slab {slab_row + 1} lower_limit ({slab_data.slab_lower_limit}) "
                        f"must be greater than previous slab's upper_limit ({prev_slab.slab_upper_limit}) for slab {slab_row + 1}."
                    )

        return self

