from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.schemas.validate_slabs_data import SlabInputField, ValidateSlabsDataRequest, ValidateSlabsDataResponse
from app.services.currencies.models.tenant_currency import TenantCurrency
from app.constants.enums.margin_enums import MarginSlabUnit
from app.services.margins.schemas.validate_slabs_data import SlabInputData, SlabPayloadData


def _extract_field_value(slab_data: SlabInputData, key: str) -> Any:
    field = getattr(slab_data, key, None)

    if isinstance(field, SlabInputField):
        return field.user_input
    return field


def _cast_to_int(value: Any, allow_infinity: bool = False) -> int | None:
    if value is None:
        return None
    try:
        value_str = str(value).strip()
        if not value_str:
            return None
        if value is None and allow_infinity:
            return None
        return int(value_str)
    except (ValueError, TypeError):
        return None


def _cast_to_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def _count_decimal_places(value: float) -> int:
    """Count the number of decimal places in a float value."""
    if value is None:
        return 0
    value_str = str(value)
    if '.' not in value_str:
        return 0
    decimal_part = value_str.split('.')[1]
    # Remove trailing zeros
    decimal_part = decimal_part.rstrip('0')
    return len(decimal_part)


def _is_integer(value: float) -> bool:
    """Check if a float value is actually an integer (no decimal part)."""
    if value is None:
        return False
    return value == int(value)


def _cast_to_str(value: Any) -> str | None:
    if value is None:
        return None
    try:
        return str(value)
    except (ValueError, TypeError):
        return None


def _build_field_dict(slab_data: SlabInputData, key: str, value: Any, error_message: str | None) -> dict:
    field_dict = getattr(slab_data, key, None)

    if isinstance(field_dict, SlabInputField):
        # Convert Pydantic model to dict
        field_dict = {
            "user_input": field_dict.user_input,
            "error_message": error_message
        }
    else:
        field_dict = {"user_input": value, "error_message": error_message}

    return field_dict


async def ValidateSlabsDataTiered(slabs_data: list[SlabInputData], db_session: AsyncSession) -> tuple[list[SlabInputData], list[SlabPayloadData]]:
    result = []
    payload = []
    errors_count = 0

    # Fetch all currency IDs and codes once before the loop
    query = select(TenantCurrency.id, TenantCurrency.alphabetic_code)
    result_query = await db_session.execute(query)
    tenant_currencies = result_query.all()
    tenant_currencies_codes = {code: currency_id for currency_id, code in tenant_currencies if code is not None}

    for slab_data in slabs_data:
        # Extract and cast values from nested objects
        level = _cast_to_int(_extract_field_value(slab_data, "slab"))
        unit = _cast_to_str(_extract_field_value(slab_data, "unit"))
        
        margin_value = _cast_to_float(_extract_field_value(slab_data, "margin_value"))
        margin_min_value = _cast_to_float(_extract_field_value(slab_data, "margin_min_value"))
        margin_max_value = _cast_to_float(_extract_field_value(slab_data, "margin_max_value"))
        currency = _cast_to_str(_extract_field_value(slab_data, "currency"))

        # Initialize error messages
        level_error_message = None
        lower_limit_error_message = None
        upper_limit_error_message = None
        unit_error_message = None
        margin_value_error_message = None
        margin_min_value_error_message = None
        margin_max_value_error_message = None
        currency_error_message = None

        # Validate unit first (moved to top to use for lower_limit and upper_limit validation)
        if unit is None or unit == "":
            unit_error_message = "Unit is required."
        elif unit is not None:
            if unit not in MarginSlabUnit._value2member_map_:
                unit_error_message = f"Unit ({unit}) is not valid."
        
        # Determine if unit is volume (for integer validation of limits)
        is_volume_unit = unit == MarginSlabUnit.PER_CONTAINER.value if unit else False

        # Extract and cast lower_limit and upper_limit as floats
        lower_limit_raw = _extract_field_value(slab_data, "lower_limit")
        upper_limit_raw = _extract_field_value(slab_data, "upper_limit")
        
        lower_limit = _cast_to_float(lower_limit_raw)
        upper_limit = _cast_to_float(upper_limit_raw) if upper_limit_raw is not None else None

        # Validate level
        if level is None:
            level_error_message = "Slab level is required."
        
        # Validate lower_limit
        if lower_limit is None:
            # lower_limit_error_message = "Slab is missing lower_limit."
            # Handle at frontend level by disabling the field - (Disabling Field should not send errors in tabulator (Ritik Goyal))
            pass
        elif lower_limit <= 0:
            lower_limit_error_message = f"Slab Lower Limit ({lower_limit}) must be greater than 0."
        elif is_volume_unit and not _is_integer(lower_limit):
            lower_limit_error_message = f"Slab Lower Limit ({lower_limit}) must be an integer when unit type is volume."
        elif not is_volume_unit and _count_decimal_places(lower_limit) > 5:
            lower_limit_error_message = f"Slab Lower Limit ({lower_limit}) cannot have more than 5 decimal places."

        # Validate that lower_limit is equal to 1 for 1st slab
        if level is not None and level == 1:
            if lower_limit is not None and _cast_to_int(lower_limit) != 1:
                lower_limit_error_message = "Slab Lower Limit must be equal to 1"

        # Validate upper_limit for non-last slabs
        if level is not None and level < len(slabs_data):
            if upper_limit is None:
                upper_limit_error_message = "Only the last slab can have Upper Limit as Infinity/Null."
            elif upper_limit <= 0:
                upper_limit_error_message = f"Slab Upper Limit ({upper_limit}) must be greater than 0."
            elif is_volume_unit and not _is_integer(upper_limit):
                upper_limit_error_message = f"Slab Upper Limit ({upper_limit}) must be an integer when unit type is volume."
            elif not is_volume_unit and _count_decimal_places(upper_limit) > 5:
                upper_limit_error_message = f"Slab Upper Limit ({upper_limit}) cannot have more than 5 decimal places."
        
        # Validate upper_limit > lower_limit (when upper_limit is not null)
        if upper_limit is not None and lower_limit is not None and upper_limit <= lower_limit:
            upper_limit_error_message = f"Slab Upper Limit ({upper_limit}) must be greater than Lower Limit ({lower_limit})."
        
        # Validate ordering: next slab's lower_limit > previous slab's upper_limit
        if level is not None and level > 1:
            prev_slab_data = slabs_data[level - 2]
            prev_upper_limit_input = _extract_field_value(prev_slab_data, "upper_limit")
            prev_upper_limit = _cast_to_float(prev_upper_limit_input) if prev_upper_limit_input is not None else None

            if lower_limit is not None and prev_upper_limit is not None and lower_limit <= prev_upper_limit:
                lower_limit_error_message = f"Slab Lower Limit ({lower_limit}) must be greater than previous slab's Upper Limit ({prev_upper_limit})."
        
        # Validate margin values (percent, min_value, max_value)
        # Assuming tiered slabs based on context
        if margin_value is None:
            margin_value_error_message = "Margin value is required."
        elif margin_value <= 0 or margin_value > 100:
            margin_value_error_message = f"Margin value ({margin_value}) must be between 0 and 100."

        if margin_min_value is None:
            margin_min_value_error_message = "Margin min value is required."
        elif margin_min_value <= 0:
            margin_min_value_error_message = f"Margin min value ({margin_min_value}) must be greater than 0"

        if margin_max_value is None:
            margin_max_value_error_message = "Margin max value is required."
        elif margin_max_value <= 0:
            margin_max_value_error_message = f"Margin max value ({margin_max_value}) must be greater than 0"
        elif margin_min_value is not None and margin_max_value <= margin_min_value:
            margin_max_value_error_message = f"Margin max value ({margin_max_value}) must be greater than margin min value ({margin_min_value})"

        if currency is None or currency == "":
            currency_error_message = "Currency is required."
        elif currency is not None:
            if currency not in tenant_currencies_codes.keys():
                currency_error_message = f"Currency ({currency}) is not valid."

        if currency_error_message is not None:
            tenant_currency_id = None
        else:
            tenant_currency_id = tenant_currencies_codes.get(currency, None)

        if is_volume_unit:
            lower_limit = _cast_to_int(lower_limit_raw)
            upper_limit = _cast_to_int(upper_limit_raw) if upper_limit_raw is not None else None

        level_value_dict = _build_field_dict(slab_data, "slab", level, level_error_message)
        lower_limit_value_dict = _build_field_dict(slab_data, "lower_limit", lower_limit, lower_limit_error_message)
        upper_limit_value_dict = _build_field_dict(slab_data, "upper_limit", upper_limit, upper_limit_error_message)
        unit_value_dict = _build_field_dict(slab_data, "unit", unit, unit_error_message)
        margin_value_dict = _build_field_dict(slab_data, "margin_value", margin_value, margin_value_error_message)
        margin_min_value_dict = _build_field_dict(slab_data, "margin_min_value", margin_min_value, margin_min_value_error_message)
        margin_max_value_dict = _build_field_dict(slab_data, "margin_max_value", margin_max_value, margin_max_value_error_message)
        currency_value_dict = _build_field_dict(slab_data, "currency", currency, currency_error_message)

        result_slab = {
            "slab": level_value_dict,
            "lower_limit": lower_limit_value_dict,
            "upper_limit": upper_limit_value_dict,
            "unit": unit_value_dict,
            "margin_value": margin_value_dict,
            "margin_min_value": margin_min_value_dict,
            "margin_max_value": margin_max_value_dict,
            "currency": currency_value_dict,
        }
    
        slab_payload = {
            "slab_level": level,
            "slab_lower_limit": lower_limit,
            "slab_upper_limit": upper_limit,
            "slab_unit": unit,
            "margin_value": margin_value,
            "margin_min_value": margin_min_value,
            "margin_max_value": margin_max_value,
            "tenant_currency_id": tenant_currency_id,
            "tenant_currency": currency,
        }

        if any([level_error_message, lower_limit_error_message, upper_limit_error_message, unit_error_message, margin_value_error_message, margin_min_value_error_message, margin_max_value_error_message, currency_error_message]):
            errors_count += 1

        payload.append(slab_payload)
        result.append(result_slab)

    return result, payload, errors_count


class ValidateSlabsData(AsyncBaseCommand):
    def __init__(self, request_dto: ValidateSlabsDataRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
    
    async def execute(self) -> ValidateSlabsDataResponse:
        validated_slabs_data, validated_slabs_payload, errors_count = await ValidateSlabsDataTiered(slabs_data=self.request_dto.slabs_input_data, db_session=self.db_session)
        return ValidateSlabsDataResponse(slabs_input_data=validated_slabs_data, slabs_payload_data=validated_slabs_payload, errors_count=errors_count)

