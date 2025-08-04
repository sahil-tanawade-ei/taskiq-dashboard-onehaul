from starlette.requests import Request

from app.db.transaction import transaction
from app.services.communications.commands.register_fcm_device import RegisterFcmDevice
from app.services.communications.communication_api_router import CommunicationApiRouter
from app.services.communications.schemas.register_fcm_device import (
    RegisterFcmDeviceRequest,
    RegisterFcmDeviceResponse,
)

router = CommunicationApiRouter()


@router.post("/register_fcm_device", response_model=RegisterFcmDeviceResponse)
async def register_fcm_device(request: Request, request_dto: RegisterFcmDeviceRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = RegisterFcmDevice(request=request, request_dto=request_dto, db_session=db_session)
        return await command.run()
