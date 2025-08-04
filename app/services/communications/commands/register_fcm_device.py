import novu_py
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.extensions.base_command import AsyncBaseCommand
from app.services.communications.repositories.communication_fcm_device_repository import (
    CommunicationFcmDeviceRepository,
)
from app.services.communications.schemas.communication_fcm_device import (
    CommunicationFcmDeviceCreate,
)
from app.services.communications.schemas.register_fcm_device import (
    RegisterFcmDeviceRequest,
    RegisterFcmDeviceResponse,
)
from app.utils.novu_helper import get_novu_subscriber_id, update_subscriber_credentials


class RegisterFcmDevice(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: RegisterFcmDeviceRequest,
                 db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.fcm_device_repo = CommunicationFcmDeviceRepository(db_session=db_session)
        self.current_user = request.state.current_user
        self.current_tenant = request.state.current_tenant
        self.user_session_id = request.state.session_id
        self.platform_mode =  self.request_dto.platform_mode # todo chanage after platform mode corrected

    async def execute(self) -> RegisterFcmDeviceResponse:
        fcm_device_data = {
            "token": self.request_dto.token,
            "user_session_id": self.user_session_id,
            "state": "active",
            "user_id": self.current_user['id'],
            "platform_mode": self.platform_mode
        }

        fcm_device_create_dto = CommunicationFcmDeviceCreate.model_validate(fcm_device_data)

        fcm_device = await self.fcm_device_repo.create_fcm_device(
            dto=fcm_device_create_dto
        )

        subscriber_credentials_info = {
            "provider_id": novu_py.ChatOrPushProviderEnum.FCM,
            "credentials": {
                "device_tokens": [
                    self.request_dto.token
                ]
            }
        }

        subscriber_id = get_novu_subscriber_id(self.current_tenant.oh_tenant_id, self.current_user['reference_id'])

        await update_subscriber_credentials(subscriber_id=subscriber_id, subscriber_credentials_info=subscriber_credentials_info)

        return RegisterFcmDeviceResponse.model_validate(fcm_device)
