from datetime import datetime
from uuid import UUID

from pydantic import EmailStr, computed_field
from uuid import UUID

from app.constants.enums.global_enums import Platform
from app.constants.enums.user_session_enums import UserSessionAuthMode
from app.extensions.base_schema import BaseSchema


class UserCreate(BaseSchema):
    name: str
    email: EmailStr
    alternate_email: EmailStr | None = None
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    alternate_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None
    password: str | None = None
    oh_user_id: int | None = None


class UserUpdate(BaseSchema):
    id: int
    name: str | None = None
    email: EmailStr | None = None
    alternate_email: EmailStr | None = None
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    alternate_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None


class UserRead(BaseSchema):
    id: int
    name: str | None = None
    email: EmailStr | None = None
    alternate_email: EmailStr | None = None
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    alternate_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None

    @computed_field
    @property
    def user_id(self) -> int:
        return self.id


class UserSessionCreate(BaseSchema):
    auth_mode: UserSessionAuthMode
    platform: Platform
    user_ip: str
    user_agent: str
    expires_at: datetime | None = None
    city: str | None = None
    region: str | None = None
    country: str | None = None
    browser: str | None = None
    os: str | None = None
    device: str | None = None
    device_type: str | None = None


class UserReadSummary(BaseSchema):
    id: int
    name: str | None = None
    email: EmailStr | None = None
    alternate_email: EmailStr | None = None
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    alternate_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None
    work_scope: str | None = None
    tags: list[str] | None = None
    reference_id: UUID | str | None = None
