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
    slab_level: int | None = None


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
    slab_level: int | None = None


class ValidateSlabsDataTiered(BaseSchema):
    slabs_data: list[MarginSlabCreate]

    @model_validator(mode="after")
    def validate_slabs_data_tiered(self):
        slabs_data = self.slabs_data

        error_messages = {}
        errors_count = 0

        for slab_data in (slabs_data):
            slab_level = slab_data.slab_level
            error = {}

            lower_limit_error_message = None
            upper_limit_error_message = None
            margin_value_error_message = None
            margin_min_value_error_message = None
            margin_max_value_error_message = None

            if slab_data.slab_lower_limit is None: # Validate that all tiered slabs have lower_limit
                lower_limit_error_message = f"Slab is missing lower_limit."
            elif slab_data.slab_lower_limit <= 0: # Validate that lower_limit is greater than 0
                lower_limit_error_message = f"Slab lower limit ({slab_data.slab_lower_limit}) must be greater than 0."

            # Validate that lower_limit is equal to 1 for 1st slab
            if slab_data.slab_level == 1:
                if slab_data.slab_lower_limit != 1:
                    lower_limit_error_message = f"Slab lower_limit must be equal to 1"

            if slab_data.slab_level < len(slabs_data):
                if slab_data.slab_upper_limit is None: # Validate that upper_limit is not null for non-last slabs
                    upper_limit_error_message = f"Only the last slab can have upper_limit as infinity."
                elif slab_data.slab_upper_limit <= 0: # Validate that upper_limit is greater than 0
                    upper_limit_error_message = f"Slab upper_limit ({slab_data.slab_upper_limit}) must be greater than 0."

            # Validate upper_limit > lower_limit (when upper_limit is not null)
            if slab_data.slab_upper_limit is not None and slab_data.slab_lower_limit is not None and slab_data.slab_upper_limit <= slab_data.slab_lower_limit:
                upper_limit_error_message = f"Slab upper_limit ({slab_data.slab_upper_limit}) must be greater than lower_limit ({slab_data.slab_lower_limit})."

            # Validate ordering: next slab's lower_limit > previous slab's upper_limit
            if slab_data.slab_level > 1:
                prev_slab = slabs_data[slab_data.slab_level - 2]

                if slab_data.slab_lower_limit is not None and prev_slab.slab_upper_limit is not None and slab_data.slab_lower_limit <= prev_slab.slab_upper_limit:
                    lower_limit_error_message = f"Slab lower_limit ({slab_data.slab_lower_limit}) must be greater than previous slab's upper_limit ({prev_slab.slab_upper_limit})."

            # Validate margin values for tiered slabs
            if slab_data.slab_type == MarginSlabType.TIER.value:
                if slab_data.margin_value is None: # Validate that margin_value is not null
                    margin_value_error_message = f"Margin value is required."
                elif slab_data.margin_value <= 0 or slab_data.margin_value > 100: # Validate that margin_value is greater than 0 and less than 1
                    margin_value_error_message = f"Margin value ({slab_data.margin_value}) must be greater than 0 and less than 100."

                if slab_data.margin_min_value is None: # Validate that margin_min_value is not null
                    margin_min_value_error_message = f"Margin min value is required."
                elif slab_data.margin_min_value <= 0: # Validate that margin_min_value is greater than 0
                    margin_min_value_error_message = f"Margin min value ({slab_data.margin_min_value}) must be greater than 0"

                if slab_data.margin_max_value is None: # Validate that margin_max_value is not null
                    margin_max_value_error_message = f"Margin max value is required."
                elif slab_data.margin_max_value <= 0: # Validate that margin_max_value is greater than 0
                    margin_max_value_error_message = f"Margin max value ({slab_data.margin_max_value}) must be greater than 0"
                elif slab_data.margin_max_value <= slab_data.margin_min_value: # Validate that margin_max_value is greater than margin_min_value
                    margin_max_value_error_message = f"Margin max value ({slab_data.margin_max_value}) must be greater than margin min value ({slab_data.margin_min_value})"
            elif slab_data.slab_type == MarginSlabType.FLAT.value:
                if slab_data.margin_value is None:
                    margin_value_error_message = f"Margin value is required for flat slab type."
                elif slab_data.margin_value <= 0: # Validate that margin_value is greater than 0
                    margin_value_error_message = f"Margin value ({slab_data.margin_value}) must be greater than 0."

                if slab_data.margin_min_value is not None:
                    margin_min_value_error_message = f"Margin min value must be null for flat slab type."

                if slab_data.margin_max_value is not None:
                    margin_max_value_error_message = f"Margin max value must be null for flat slab type."

            error = {
                "lower_limit": {"user_input": slab_data.slab_lower_limit, "error_message": lower_limit_error_message},
                "upper_limit": {"user_input": slab_data.slab_upper_limit, "error_message": upper_limit_error_message},
                "margin_value": {"user_input": slab_data.margin_value, "error_message": margin_value_error_message},
                "margin_min_value": {"user_input": slab_data.margin_min_value, "error_message": margin_min_value_error_message},
                "margin_max_value": {"user_input": slab_data.margin_max_value, "error_message": margin_max_value_error_message}
            }

            if any([lower_limit_error_message, upper_limit_error_message, margin_value_error_message, margin_min_value_error_message, margin_max_value_error_message]):
                errors_count += 1

            error_messages[slab_level] = error

        errors = {
            "slab_data_errors": error_messages,
            "errors_count": errors_count
        }

        if errors_count > 0:
            raise AppValidationError(errors)

        return self
