from typing import Any

from app.extensions.base_schema import BaseSchema


class LoginRequest(BaseSchema):
    email: str
    password: str


class LoginResponse(BaseSchema):
    user_id: int
    access_token: str
    success: bool | None = True
    tenant_user: dict[str, Any]
