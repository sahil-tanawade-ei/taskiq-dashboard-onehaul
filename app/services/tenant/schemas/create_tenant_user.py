from pydantic import EmailStr, field_validator

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantLoginMethods
from app.extensions.base_schema import BaseSchema


class RequestUserDetailsDto(BaseSchema):
    name: str
    email: EmailStr
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    alternate_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None
    profile_picture_url: str | None = None
    location_id: int | None = None


class RequestEmploymentDetailsDto(BaseSchema):
    employment_entity_id: int
    reporting_manager_id: int | None = None
    country_id: int | None = None
    is_exclusive: bool = False
    exclusive_entity_id: int | None = None


class RequestLoginDetailsDto(BaseSchema):
    method_name: TenantLoginMethods
    password: str | None = None
    send_password_link: bool = False


class CreateTenantUserRequestDto(BaseSchema):
    user_details: RequestUserDetailsDto
    employment_details: RequestEmploymentDetailsDto
    login_details: list[RequestLoginDetailsDto]
    platform_modes: list[PlatformModes]
    onboarding_method: str = "direct"
    send_email_notification: bool = False


class CreateTenantUserResponseDto(BaseSchema):
    success: bool
    message: str
    tenant_user_id: int
