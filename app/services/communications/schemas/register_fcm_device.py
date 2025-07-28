from app.constants.enums.global_enums import PlatformModes
from app.extensions.base_schema import BaseSchema


class RegisterFcmDeviceRequest(BaseSchema):
    token: str
    platform_mode: str


class RegisterFcmDeviceResponse(BaseSchema):
    id: int