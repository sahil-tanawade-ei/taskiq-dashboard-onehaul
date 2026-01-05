from app.extensions.base_command import BaseCommand
from app.services.communications.schemas.send_communication import (
    SendCommunicationRequest,
    SendCommunicationResponse,
)
from app.utils.novu_helper import trigger


class SendCommunication(BaseCommand):
    def __init__(self, request_dto: SendCommunicationRequest):
        self.request_dto = request_dto

    async def execute(self) -> SendCommunicationResponse:
        overrides = {
            "email": {
                "cc": self.request_dto.cc or [],
                "bcc": self.request_dto.bcc or [],
            }
        }

        response = await trigger(
            workflow_id=self.request_dto.workflow_id,
            subscriber_id=self.request_dto.subscriber_id,
            payload=self.request_dto.payload,
            overrides=overrides,
        )

        return SendCommunicationResponse(
            status=response.get('status'),
            transaction_id=response.get('transaction_id'),
        )
