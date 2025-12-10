from typing import Any
from app.extensions.base_schema import BaseSchema


class SlabField(BaseSchema):
    user_input: Any
    error_message: str | None = None


class SlabInputData(BaseSchema):
    slab: SlabField | int | None = None
    lower_limit: SlabField | int | None = None
    upper_limit: SlabField | int | None = None
    unit: SlabField | str | None = None
    margin_value: SlabField | float | None = None
    margin_min_value: SlabField | float | None = None
    margin_max_value: SlabField | float | None = None
    currency: SlabField | str | int | None = None
    _errors: SlabField | None = None


class ValidateSlabsDataRequest(BaseSchema):
    slabs_input_data: list[SlabInputData]


class SlabPayloadData(BaseSchema):
    slab_level: int
    slab_lower_limit: int
    slab_upper_limit: int
    slab_unit: str
    margin_value: float
    margin_min_value: float
    margin_max_value: float
    currency: str


class ValidateSlabsDataResponse(BaseSchema):
    slabs_input_data: list[SlabInputData]
    slabs_payload_data: list[SlabPayloadData]

