from app.extensions.base_command import BaseCommand
from app.services.tenant.schemas.create_novu_subscriber import (
    CreateNovuSubscriberRequest,
    CreateNovuSubscriberResponse,
)
from app.utils.novu_helper import create_subscriber

class CreateNovuSubscriber(BaseCommand):
    def __init__(self, request_dto: CreateNovuSubscriberRequest):
        self.request_dto = request_dto

    async def execute(self) -> CreateNovuSubscriberResponse:
        subscriber_info = self.request_dto.model_dump()
        response = await create_subscriber(subscriber_info)
        result = response.get("result")
        if hasattr(result, "to_dict"):
            result_data = result.to_dict()
        elif hasattr(result, "__dict__"):
            result_data = dict(result.__dict__)
        else:
            result_data = result
        return CreateNovuSubscriberResponse(data=result_data) 