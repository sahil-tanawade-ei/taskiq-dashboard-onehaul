from typing import Any

from app.constants.enums.user_session_enums import MaxAllowedActiveSessions
from app.extensions.base_schema import BaseSchema


class LoginRequest(BaseSchema):
    email: str
    password: str


class LoginResponse(BaseSchema):
    user_id: int
    access_token: str
    success: bool | None = True
    tenant_user: dict[str, Any]
    is_totp_setup_required: bool | None = False
    is_totp_verification_required: bool | None = False
    active_session_counts: int = MaxAllowedActiveSessions.DEFAULT_LIMIT.value
    is_max_session_limit_reached: bool = False
