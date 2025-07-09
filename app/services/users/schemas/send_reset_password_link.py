from pydantic import UUID4

from app.extensions.base_schema import BaseSchema


class SendResetPasswordLinkRequestDto(BaseSchema):
    email: str


class ResetPasswordLinkResponseDto(BaseSchema):
    message: str
    reference_id: UUID4  # = todo - Remove this field once the email flow is implemented
