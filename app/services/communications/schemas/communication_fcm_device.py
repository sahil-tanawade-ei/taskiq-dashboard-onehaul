from app.constants.enums.communication_enums import CommunicationFcmDeviceState
from app.constants.enums.global_enums import PlatformModes
from app.extensions.base_schema import BaseSchema


class BaseCommunicationFcmDeviceSchema(BaseSchema):
    user_id: int
    user_session_id: int
    platform_mode: PlatformModes
    token: str


class CommunicationFcmDeviceCreate(BaseCommunicationFcmDeviceSchema):
    state: CommunicationFcmDeviceState = CommunicationFcmDeviceState.ACTIVE


class CommunicationFcmDeviceRead(BaseCommunicationFcmDeviceSchema):
    id: int
    state: CommunicationFcmDeviceState
