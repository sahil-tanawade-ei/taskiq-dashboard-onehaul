from app.extensions.base_schema import BaseSchema


class UpdateUserRequestDto(BaseSchema):
    id: int | None = None
    name: str | None = None
    email: str | None = None
    password: str | None = None
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    profile_image_url: str | None = None


class UpdateUserResponseDto(BaseSchema):
    success: bool
    message: str
    id: int