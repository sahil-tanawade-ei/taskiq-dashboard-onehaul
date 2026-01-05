from pydantic import EmailStr

from app.extensions.base_schema import BaseSchema


class CreateUserRequest(BaseSchema):
    name: str
    email: EmailStr
    alternate_email: EmailStr | None = None
    primary_mobile_number: str
    primary_mobile_country_code: str
    alternate_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None
    password: str
    oh_user_id: int | None = None


class CreateUserResponse(BaseSchema):
    id: int
    name: str
    email: EmailStr
