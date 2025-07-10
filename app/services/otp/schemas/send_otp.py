from app.constants.enums.global_enums import Platform
from app.constants.enums.otp_enums import ContactType, Purpose
from app.extensions.base_schema import BaseSchema


class SendOtpRequest(BaseSchema):
    contact_type: ContactType
    contact_value: str
    purpose: Purpose
    platform: Platform = Platform.APP
