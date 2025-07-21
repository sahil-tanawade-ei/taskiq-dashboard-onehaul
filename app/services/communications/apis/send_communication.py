from fastapi import APIRouter
from starlette.requests import Request

from app.services.communications.commands.send_communication import SendCommunication
from app.services.communications.schemas.send_communication import SendCommunicationRequest, SendCommunicationResponse

router = APIRouter()


@router.post("/send-communication", response_model=SendCommunicationResponse)
async def send_communication(
    request: Request,
    request_dto: SendCommunicationRequest,
):
    send_communication_command = SendCommunication(request_dto=request_dto)
    response = await send_communication_command.execute()
    return response 