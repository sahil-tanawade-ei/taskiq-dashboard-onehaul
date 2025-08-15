from __future__ import annotations

from app.extensions.base_schema import BaseSchema


class BaseOperatorShippingLineSchema(BaseSchema):
    operator_id: int
    scac_code: str | None = None
    smdg_code: str | None = None
    is_nvocc: bool | None = None
    is_primary_vocc: bool | None = None
    tracking_link: str | None = None
    schedules_link: str | None = None
    local_charges_link: str | None = None
    utility_operator_shipping_line_id: int | None = None  # Optional field for utility reference ID


class OperatorShippingLineCreate(BaseOperatorShippingLineSchema):
    operator_id: int


class OperatorShippingLineRead(BaseOperatorShippingLineSchema):
    id: int
    operator_id: int

