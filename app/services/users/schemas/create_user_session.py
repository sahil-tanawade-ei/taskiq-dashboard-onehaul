from datetime import datetime

from app.constants.enums.global_enums import Platform
from app.constants.enums.user_session_enums import UserSessionAuthMode
from app.extensions.base_schema import BaseSchema


class CreateUserSessionRequest(BaseSchema):
    user_id: int
    auth_mode: UserSessionAuthMode
    user_ip: str
    user_agent: dict
    expires_at: datetime | None = None


class CreateUserSessionResponse(BaseSchema):
    session_id: int
    user_id: int
    auth_mode: UserSessionAuthMode
    platform: Platform
