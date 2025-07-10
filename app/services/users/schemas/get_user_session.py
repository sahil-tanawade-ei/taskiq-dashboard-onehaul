from app.extensions.base_schema import BaseSchema


class GetUserSessionRequest(BaseSchema):
    session_id: int
