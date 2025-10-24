from app.constants.enums.rms_enums import RateAdditionMode, RateDetailSessionSessionType
from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto
from datetime import datetime
from typing import Optional


class DirectFilterFields(BaseSchema):
    rate_addition_mode: RateAdditionMode = RateAdditionMode.MANUAL_BULK_ADD



class IndirectFilterFields(BaseSchema):
    session_type: RateDetailSessionSessionType | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class RateDetailSessionRead(BaseSchema):
    id: int
    rate_detail_id: int
    session_type: str
    state: Optional[str] = None
    data_format: Optional[str] = None
    content: dict | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class RateDetailWithSessions(BaseSchema):
    id: int
    rate_addition_mode: Optional[str] = None
    sessions: list[RateDetailSessionRead] | None = None


class ListSeaFclDraftRateDetailsRequest(BaseListRequestDto):
    filters: AllFilterFields | None = None
    include_sessions: bool = False
    draft_rates: bool = False


class ListSeaFclDraftRateDetailsResponse(BaseListResponseDto):
    data: list[int] | list[RateDetailWithSessions] | None = None
