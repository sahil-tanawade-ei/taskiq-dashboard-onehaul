from typing import Any

from app.extensions.base_schema import BaseSchema


class GetChargeCodeConfigsRequest(BaseSchema):
    applicable_units: bool | None = False
    charge_categories: bool | None = False
    applicability: bool | None = None
    charge_types: bool | None = False
    service_types: bool | None = False
    charge_unit_calculations: bool | None = False


class GetChargeCodeConfigsResponse(BaseSchema):
    applicable_units: dict[str, Any] | None = None
    charge_categories: dict[str, Any] | None = None
    applicability: dict[str, Any] | None = None
    charge_types: dict[str, Any] | None = None
    service_types: dict[str, Any] | None = None
    charge_unit_calculations: dict[str, Any] | None = None
