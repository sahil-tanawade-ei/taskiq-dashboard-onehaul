from typing import Any

from pydantic import UUID4

from app.extensions.base_schema import BaseSchema


class VerifyLoginOtpRequest(BaseSchema):
    otp_code: str
    reference_id: UUID4


class VerifyLoginOtpResponse(BaseSchema):
    success: bool
    access_token: str
    user_id: int
    tenant_user: dict[str, Any]
    active_session_counts: int
    is_max_session_limit_reached: bool
