from typing import Any

from app.extensions.base_schema import BaseSchema


class VerifyMicrosoftRequest(BaseSchema):
    code: str
    state: str

class VerifyMicrosoftResponse(BaseSchema):
    user_id: int
    access_token: str
    success: bool | None = True
    tenant_user: dict[str, Any]
    active_session_counts: int | None = 0
    is_max_session_limit_reached: bool | None = False