from app.extensions.base_schema import BaseSchema


class ValidateUserRequest(BaseSchema):
    email: str | None = None


class ValidateUserResponse(BaseSchema):
    id: int
    name: str
    email: str
    allowed_login_methods: list[str]
