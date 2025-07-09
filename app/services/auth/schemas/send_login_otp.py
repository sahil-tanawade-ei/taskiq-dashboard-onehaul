from pydantic import UUID4, EmailStr

from app.constants.enums.global_enums import Platform
from app.extensions.base_schema import BaseSchema


class SendLoginOtpRequest(BaseSchema):
    email: EmailStr
    platform: Platform = Platform.TENANT


class SendLoginOtpResponse(BaseSchema):
    reference_id: UUID4
