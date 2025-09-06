from datetime import datetime

from app.constants.enums.global_enums import Platform
from app.constants.enums.user_session_enums import UserSessionAuthMode, UserSessionDeviceType
from app.extensions.base_schema import BaseSchema


class CreateUserSessionRequest(BaseSchema):
    user_id: int
    auth_mode: UserSessionAuthMode
    user_ip: str
    user_agent: str
    expires_at: datetime | None = None
    city: str | None = None
    region: str | None = None
    country: str | None = None
    browser: str | None = None
    os: str | None = None
    device: str | None = None
    device_type: UserSessionDeviceType | None = None
    is_totp_verified: bool = False


class CreateUserSessionResponse(BaseSchema):
    session_id: int
    user_id: int
    auth_mode: UserSessionAuthMode
    platform: Platform
