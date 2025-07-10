from pydantic import UUID4

from app.extensions.base_schema import BaseSchema


class ResetUserPasswordRequestDto(BaseSchema):
    reference_id: UUID4
    password: str


class ResetUserPasswordResponseDto(BaseSchema):
    message: str