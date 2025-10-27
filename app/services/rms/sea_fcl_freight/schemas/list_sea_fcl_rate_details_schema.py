from app.constants.enums.rms_enums import RateAdditionMode, RateDetailSessionSessionType, RateDetailState
from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto
from datetime import datetime
from typing import Optional

from app.services.organization.schemas.organization import OrganizationReadSummary
from app.services.rms.schemas.rate_detail import RateDetailRead
from app.services.users.schemas.user_schema import UserReadSummary


class DirectFilterFields(BaseSchema):
    rate_addition_mode: RateAdditionMode = RateAdditionMode.MANUAL_BULK_ADD
    state: RateDetailState | None = None


class IndirectFilterFields(BaseSchema):
    pass


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class RateDetailSessionRead(BaseSchema):
    id: int
    rate_detail_id: int
    session_type: str
    state: Optional[str] = None
    stats: dict[str, int] | None = None
    data_format: Optional[str] = None
    content: dict | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class RateDetailWithSessions(RateDetailRead):
    session: RateDetailSessionRead | None = None
    added_by_user: UserReadSummary | None = None
    organization: OrganizationReadSummary | None = None


class ListSeaFclDraftRateDetailsRequest(BaseListRequestDto):
    filters: AllFilterFields | None = None
    include_sessions: bool = False
    current_entity_id: int | None = None
    draft_rates: bool = False


class ListSeaFclDraftRateDetailsResponse(BaseListResponseDto):
    data: list[RateDetailWithSessions] | None = None
