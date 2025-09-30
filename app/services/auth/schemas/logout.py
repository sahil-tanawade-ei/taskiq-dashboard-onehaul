from app.extensions.base_schema import BaseSchema


class ForceLogoutSession(BaseSchema):
    user_session_id: int | None = None


class LogoutRequest(BaseSchema):
    user_id: int
    user_session_id: int
    current_session_id: int | None = None


class LogoutResponse(BaseSchema):
    success: bool
    message: str
