from datetime import datetime

from app.constants.enums.global_enums import Platform
from app.constants.enums.otp_enums import ContactType, Purpose
from app.extensions.base_schema import BaseSchema


class OtpCreate(BaseSchema):
    contact_type: str
    contact_value: str
    purpose: str
    platform: str
    expires_at: datetime | None = None


class OtpUpdate(BaseSchema):
    id: int
    is_used: bool | None = None
    expires_at: datetime | None = None


class MarkOtpUsed(BaseSchema):
    reference_id: str
    is_used: bool = True


class GetLatestOtp(BaseSchema):
    contact_type: ContactType
    contact_value: str
    purpose: Purpose
    platform: Platform
