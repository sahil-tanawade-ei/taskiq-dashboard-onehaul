from pydantic import EmailStr

from app.extensions.base_schema import BaseSchema


class CreateUserRequest(BaseSchema):
    name: str
    email: EmailStr
    primary_mobile_number: str
    primary_mobile_country_code: str
    password: str
    oh_user_id: int | None = None


class CreateUserResponse(BaseSchema):
    id: int
    name: str
    email: EmailStr
