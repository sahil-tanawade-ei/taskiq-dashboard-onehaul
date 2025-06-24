from pydantic import EmailStr

from app.extensions.base_schema import BaseSchema


class UserCreate(BaseSchema):
    name: str
    email: EmailStr
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    password: str | None = None
    oh_user_id: int | None = None
