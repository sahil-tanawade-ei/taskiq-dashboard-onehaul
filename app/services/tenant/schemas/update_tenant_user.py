from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantLoginMethods
from app.extensions.base_schema import BaseSchema


class RequestUserDetailsDto(BaseSchema):
    name: str | None = None
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    profile_picture_url: str | None = None
    location_id: int | None = None


class RequestEmploymentDetailsDto(BaseSchema):
    employment_entity_id: int | None = None
    reporting_manager_id: int | None = None
    country_id: int | None = None
    is_exclusive: bool | None = None
    exclusive_entity_id: int | None = None


class RequestLoginDetailsDto(BaseSchema):
    method_name: TenantLoginMethods
    password: str | None = None
    send_password_link: bool | None = None


class UpdateTenantUserRequestDto(BaseSchema):
    id: int
    user_details: RequestUserDetailsDto | None = None
    employment_details: RequestEmploymentDetailsDto | None = None
    login_details: list[RequestLoginDetailsDto] | None = None
    platform_modes: list[PlatformModes] | None = None


class UpdateTenantUserResponseDto(BaseSchema):
    success: bool
    message: str
    id: int

