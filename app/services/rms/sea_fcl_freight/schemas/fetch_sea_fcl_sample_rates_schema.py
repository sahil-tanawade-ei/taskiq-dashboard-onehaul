import datetime
from typing import Any

from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto
from app.constants.enums.rms_enums import SeaFclFreightRateState


class DirectFilterFields(BaseSchema):
    state: SeaFclFreightRateState = SeaFclFreightRateState.DRAFT
    rate_detail_id: str


class IndirectFilterFields(BaseSchema):
    pass

class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class FetchSeaFclSampleRatesRequest(BaseListRequestDto):
    page_limit: int = 10
    filters: AllFilterFields | None = None


class FetchSeaFclSampleRatesRead(BaseSchema):
    pass
    # movement_type: str | None = None
    # origin_free_days: dict[str, Any] | None = None
    # destination_free_days: dict[str, Any] | None = None
    # trade_type: str | None = None
    # services: dict[str, Any] | None = None
    # added_services: dict[str, Any] | None = None
    # origin_location1: dict[str, Any] | None = None
    # origin_location2: dict[str, Any] | None = None
    # origin_location3: dict[str, Any] | None = None
    # destination_location1: dict[str, Any] | None = None
    # destination_location2: dict[str, Any] | None = None
    # destination_location3: dict[str, Any] | None = None
    # destination_transportation_mode1: str | None = None
    # destination_transportation_mode2: str | None = None
    # container: dict[str, Any] | None = None
    # commodity: dict[str, Any] | None = None
    # operator: dict[str, Any] | None = None
    # validity_start_date: datetime.datetime | None = None
    # validity_end_date: datetime.datetime | None = None
    # validity_basis: str | None = None
    # remarks: str | None = None
    # origin_transportation_mode1: str | None = None
    # origin_transportation_mode2: str | None = None
    # movement_via_location: dict[str, Any] | None = None

class FetchSeaFclSampleRatesResponse(BaseListResponseDto):
    data: list | None = None
