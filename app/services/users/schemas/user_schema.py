from datetime import datetime

from pydantic import EmailStr

from app.constants.enums.global_enums import Platform
from app.constants.enums.user_session_enums import UserSessionAuthMode
from app.extensions.base_schema import BaseSchema


class UserBase(BaseSchema):
    name: str
    email: EmailStr
    mobile_number: str | None = None
    mobile_country_code: str | None = None


class UserCreate(UserBase):
    password: str


class UserSessionCreate(BaseSchema):
    auth_mode: UserSessionAuthMode
    platform: Platform
    user_ip: str
    user_agent: dict
    expires_at: datetime | None = None


class UserRead(UserBase):
    id: int
    state: str
