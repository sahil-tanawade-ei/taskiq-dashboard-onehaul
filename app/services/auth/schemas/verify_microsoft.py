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