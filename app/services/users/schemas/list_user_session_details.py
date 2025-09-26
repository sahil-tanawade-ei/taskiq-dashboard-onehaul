from datetime import datetime

from app.constants.enums.global_enums import Platform
from app.constants.enums.user_session_enums import UserSessionDeviceType, UserSessionMappingState
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class IndirectFilterFields(BaseSchema):
    pass


class DirectFilterFields(BaseSchema):
    state: UserSessionMappingState | None = UserSessionMappingState.ACTIVE.value
    user_id: int | None = None

class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListUserSessionDetailsRequest(BaseListRequestDto):
    filters: AllFilterFields | None = None
    current_session_id: int | None = None

class ListUserSessionDetailsSummary(BaseSchema):
    platform: Platform | None = None
    state: UserSessionMappingState | None = None
    created_at: datetime
    updated_at: datetime
    city: str | None = None
    region: str | None = None
    country: str | None = None
    browser: str | None = None
    os: str | None = None
    is_current_session: bool = False
    device: str | None = None
    device_type: UserSessionDeviceType | None = None
    id: int



class ListUserSessionDetailsResponse(BaseListResponseDto):
    data: list[ListUserSessionDetailsSummary]
    is_max_session_limit_reached: bool = False
