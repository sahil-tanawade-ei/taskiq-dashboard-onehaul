from app.extensions.base_schema import BaseSchema


class LogoutRequest(BaseSchema):
    user_id: int
    user_session_id: int


class LogoutResponse(BaseSchema):
    success: bool
    message: str
