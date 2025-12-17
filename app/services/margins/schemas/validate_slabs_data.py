from typing import Any
from app.extensions.base_schema import BaseSchema
from pydantic import Field


class SlabInputField(BaseSchema):
    user_input: Any
    # error_message: str | None = None


class SlabInputData(BaseSchema):
    slab: SlabInputField | str | int | None = None
    lower_limit: SlabInputField | str | int | None = None
    upper_limit: SlabInputField | str | int | None = None
    unit: SlabInputField | str | None = None
    margin_value: SlabInputField | str | float | None = None
    margin_min_value: SlabInputField | str | float | None = None
    margin_max_value: SlabInputField | str | float | None = None
    currency: SlabInputField | str | None = None


class ValidateSlabsDataRequest(BaseSchema):
    slabs_input_data: list[SlabInputData] = Field(min_length=2)


class SlabPayloadData(BaseSchema):
    slab_level: int | None
    slab_lower_limit: float | None
    slab_upper_limit: float | None
    slab_unit: str | None
    margin_value: float | None
    margin_min_value: float | None
    margin_max_value: float | None
    tenant_currency_id: int | None
    tenant_currency: str | None


class SlabOutputField(BaseSchema):
    user_input: Any
    error_message: str | None = None


class SlabOutputData(BaseSchema):
    slab: SlabOutputField | int | None = None
    lower_limit: SlabOutputField | int | None = None
    upper_limit: SlabOutputField | int | None = None
    unit: SlabOutputField | str | None = None
    margin_value: SlabOutputField | float | None = None
    margin_min_value: SlabOutputField | float | None = None
    margin_max_value: SlabOutputField | float | None = None
    currency: SlabOutputField | str | None = None


class ValidateSlabsDataResponse(BaseSchema):
    slabs_input_data: list[SlabOutputData]
    slabs_payload_data: list[SlabPayloadData]
    errors_count: int

